"""Second look: checks every tag of a run's listings against the image again and removes
the ones that don't fit.

    python -m first_try.step1_generate.review first_try/runs/<run_id>
    python -m first_try.step1_generate.review first_try/runs/<run_id> --only florals/2,kids/35

Every word it puts in must be on the approved list (data/vocabulary/final_vocabulary.csv,
same category, not skipped). The list has no subjects, so a new subject tag is free text.
A removed tag can be swapped for an approved word, and a list left short can get
approved words. Every title word is checked too: a wrong one is swapped or dropped, and
a missing subject is added. A subject list that is short or mostly broad words gets more
words from the same review (add_subjects). Obvious words the listing lacks are added even to a full
list (add_missing). The audience and Spoonflower styles stay as the tagger wrote them,
and so does the description unless it names something that isn't drawn (fix_description).
Code also removes the tags that break a rule it can check itself: see code_removals().
It runs on the tagger's model, never the judge's, so the judge still grades work it had
no part in.

Output: a new run folder, first_try/runs/<run_id>+<reviewer prompt>_<time>/, with the same
files as a tagger run (so the judge runs on it unchanged). Each record in items.jsonl
also has "review": what the reviewer saw, every tag it removed, swapped or added, and
any change the code refused because it would break a listing rule.
"""

import argparse
import csv
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import ClassVar, Literal

import instructor
from pydantic import BaseModel, Field, ValidationError

from shared.step2_gate.gate import FILLER, FILLER_TERMS, FREE_TEXT_CATEGORIES, PRODUCT_WORDS, VOCABULARY, load_vocabulary, stem, words
from .run import git_state, now
from .schema import DESCRIPTION_MAX_CHARS, NEVER_TAGS, SPOONFLOWER_COLORS, Listing
from .tagger import DEFAULT_MODEL, load_prompt, make_client

DEFAULT_REVIEW_PROMPT = "reviewer_v6"
DEFAULT_FILL_PROMPT = "fill_v3"
DEFAULT_REVIEW_TEMPERATURE = 0.0  # checking, not inventing
ADD_BELOW = 4  # a list gets additions only when it has fewer tags than this
TECHNIQUE_ADD_BELOW = 3  # up to 3 is enough for technique
AT_LEAST = 3  # (CarefulReview: 4) a list that ends up shorter goes back to the model once, to pick from the approved list
TEXTURE_AT_LEAST = 5  # technique on a textured solid, where the texture is most of what there is to say
MAX_MISSING = 4  # obvious words one review may add to a listing (add_missing)
SUBJECTS_WANTED = 5  # subject words come from the review itself (more_subjects), since the approved list has none
# Approved technique words that were wrong in more than 1 of 10 listings so far (or close
# to one that was): the tagger may still use them, but the second look doesn't put them in
RISKY_TECHNIQUES = {"line art", "ink", "crosshatch", "stamped", "hand stamped", "engraved", "gouache", "pencil", "block print", "indian block print", "shibori"}
# At most one mood from each group (rubric D3: a buyer would be just as happy with the other)
MOOD_GROUPS = (
    {"calm", "serene", "peaceful", "tranquil", "quiet", "relaxed", "relaxing", "soothing", "restful", "mellow"},
    {"cheerful", "happy", "joyful", "upbeat", "lighthearted", "playful", "fun"},
    {"energetic", "lively", "vibrant"},
    {"sweet", "cute"},
    {"sophisticated", "elegant", "refined", "graceful"},
    {"understated", "subtle"},
    {"bold", "striking"},
)
DECADES = {  # every way a buyer writes each decade
    "1900s": {"1900s"}, "1910s": {"1910s", "10s"}, "1920s": {"1920s", "20s", "twenties"}, "1930s": {"1930s", "30s", "thirties"},
    "1940s": {"1940s", "40s", "forties"}, "1950s": {"1950s", "50s", "fifties"}, "1960s": {"1960s", "60s", "sixties"},
    "1970s": {"1970s", "70s", "seventies"}, "1980s": {"1980s", "80s", "eighties"}, "1990s": {"1990s", "90s", "nineties"},
    "2000s": {"2000s", "00s", "y2k", "noughties", "aughts"}, "2010s": {"2010s"}, "2020s": {"2020s"},
}


# Words that say the same thing. The second look adds at most one of a group, and none when
# the title or another tag already has one (plurals are handled by same_word)
SAME_THING = (
    {"scandi", "scandinavian"}, {"boho", "bohemian"}, {"check", "checkered", "checkerboard"}, {"monochrome", "monochromatic"},
    {"maximal", "maximalist"}, {"minimal", "minimalist", "minimalism"}, {"whimsical", "whimsy"}, {"kid", "children", "child"}, {"gold", "golden"},
    {"southwest", "southwestern"}, {"beach", "beachy"}, {"texture", "textured"}, {"provence", "provencal"}, {"sea", "ocean"},
    {"wiggle", "wiggly", "squiggle", "squiggly"}, {"july 4th", "independence day"}, {"seashore", "seaside"}, {"gothic", "goth"}, {"witch", "witchy"},
    {"food", "foodie"}, {"smoke", "smoky"}, {"splatter", "paint splatter"}, {"marble", "marbling"}, {"stamped", "hand stamped"},
    {"photorealistic", "realistic"}, {"washed", "sunwashed", "stonewashed"}, {"dense", "tight"}, {"toss", "tossed"}, {"scattered", "scatter"},
    {"glam", "glamorous", "glamour"}, {"luxe", "luxury", "luxurious"}, {"silly", "funny"}, {"fall", "autumn"}, {"st patricks day", "saint patricks day"}, {"valentines", "valentines day"}, {"outdoors", "outdoorsy"},
    {"ornate", "ornamental"}, {"mid century modern", "mid century", "midcentury", "midmod"}, {"brush strokes", "brushstrokes", "brushwork"},
)


# Tags that can't both be true of one design: the second look never adds one next to the other
CONTRADICT = ({"muted", "bold"}, {"neon", "muted"})


class TagCheck(BaseModel):
    tag: str = Field(description="The tag, exactly as given")
    evidence: str = Field(description="A few words: what in the image shows it or brings it to mind, or 'none'")
    verdict: Literal["keep", "remove"]
    replacement: str | None = Field(default=None, description="Only for a removed tag: a word from the approved list of the same category, or null")
    replacement_evidence: str | None = Field(default=None, description="Only with a replacement: what in the image shows the new word")


class Addition(BaseModel):
    category: Literal["subject", "theme", "style", "pattern", "mood", "color", "technique", "use"]
    tag: str
    evidence: str = Field(description="A few words: what in the image shows it")


class TitleWord(BaseModel):
    term: str = Field(description="A word of the title, or the words that belong together (Art Nouveau), as written there")
    evidence: str = Field(description="What in the image shows it or brings it to mind; 'none' if nothing does")
    verdict: Literal["keep", "remove"]


class TitleFix(BaseModel):
    problem: str = Field(description="What is wrong with the title or missing from it")
    title: str = Field(description="The whole corrected title")


class SubjectWord(BaseModel):
    tag: str
    evidence: str = Field(description="A few words: what in the image shows it")
    kind: Literal["specific", "broad"] = Field(description="broad: a word for the whole group (flowers, animals, food)")


class Review(BaseModel):
    what_i_see: str = Field(description="From the image alone, the most obvious things first: what is drawn, any lettering, the marks, layout, scale and color story")
    checks: list[TagCheck] = Field(description="One per tag, in the order given")
    add: list[Addition] = Field(default_factory=list, description="Plain, true words for lists that are short after the removals; often empty")
    broad_subjects: list[str] = Field(default_factory=list, description="The subject tags kept that are broad words for a whole group")
    more_subjects: list[SubjectWord] = Field(default_factory=list, description="Up to 6 more true subject words, the best first")
    story: str = Field(default="", description="One sentence: what the design is as a whole, and what a design like that would be for")
    missing: list[Addition] = Field(default_factory=list, description="Up to 4 obvious words the listing lacks, from what_i_see and story; often empty")
    title_words: list[TitleWord] = Field(default_factory=list, description="Every word or fixed term of the title, in order")
    title_fix: TitleFix | None = Field(default=None, description="Null when every title word is kept and nothing important is missing")


class TagVerdict(BaseModel):
    tag: str = Field(description="The tag, exactly as given")
    verdict: Literal["keep", "remove"]
    proof: str | None = Field(default=None, description="Only for a removed tag: what you see in the image that makes it wrong")


class ObviousWord(BaseModel):
    category: Literal["subject", "theme", "pattern", "color"]
    tag: str
    where: str = Field(description="The place in the image where it shows")


class ObviousReview(BaseModel):
    """The answer to a prompt that asks for proof: tags go only with proof, and the only
    words that come in are obvious ones. No replacements and no filling up of short lists."""
    what_i_see: str = Field(description="From the image alone, the most obvious things first: what is drawn, any lettering, the marks, layout, scale and color story")
    checks: list[TagVerdict] = Field(description="One per tag, in the order given")
    missing: list[ObviousWord] = Field(default_factory=list, description="Up to 4 words a buyer sees at first glance that the listing doesn't have; often empty")
    title_words: list[TitleWord] = Field(default_factory=list, description="Every word or fixed term of the title, in order")
    title_fix: TitleFix | None = Field(default=None, description="Null when every title word is kept and nothing important is missing")

    def as_review(self) -> "Review":
        """The same answer in the form apply_review() and add_missing() read."""
        def check(c: TagVerdict) -> TagCheck:
            proof = (c.proof or "").strip()
            proven = proof.lower().rstrip(".") not in ("", "none", "nothing", "n/a", "null")
            return TagCheck(tag=c.tag, evidence=proof if proven else "no proof given", verdict="remove" if c.verdict == "remove" and proven else "keep")
        return Review(
            what_i_see=self.what_i_see, checks=[check(c) for c in self.checks], title_words=self.title_words, title_fix=self.title_fix,
            missing=[Addition(category=m.category, tag=m.tag, evidence=m.where) for m in self.missing],
        )


class SeenWord(BaseModel):
    category: Literal["subject", "theme", "style", "pattern", "mood", "color", "technique", "use"]
    tag: str
    where: str = Field(description="The place in the image where it shows")


class ShortList(BaseModel):
    category: Literal["subject", "theme", "style", "pattern", "mood", "color", "technique", "use"]
    left: list[str] = Field(description="The tags still in this category after the removals, the new title and your missing words")
    words: list[SeenWord] = Field(default_factory=list, description="Obvious words that bring it to 3, the most obvious first, and one or two spare ones")
    why_short: str | None = Field(default=None, description="Only when the words aren't enough to reach 3: nothing more is obvious, or the obvious word that isn't on the list")


class FillingReview(ObviousReview):
    """An ObviousReview that also brings short lists to AT_LEAST, so no refill step is needed."""
    least: ClassVar[int] = AT_LEAST
    missing: list[SeenWord] = Field(default_factory=list, description="Up to 4 words a buyer sees at first glance that the listing doesn't have; often empty")
    short_lists: list[ShortList] = Field(default_factory=list, description="One entry per category left with fewer than 3 tags; empty when there is none")


NOTHING = ("", "none", "nothing", "n/a", "null")


def said(text: str | None) -> str:
    """What the model wrote, or "" when it wrote none."""
    text = (text or "").strip()
    return "" if text.lower().rstrip(".") in NOTHING else text


class PointedCheck(BaseModel):
    tag: str = Field(description="The tag, exactly as given")
    where: str = Field(description="The thing in the image that shows it, or 'none' after a second look")
    instead: str | None = Field(default=None, description="Only when where is none or the tag is wrong: what you do see in the place where the tag should show")
    verdict: Literal["keep", "remove"]


class MoodCheck(BaseModel):
    tag: str = Field(description="The mood tag, exactly as given")
    feeling: str = Field(description="A few words: what a buyer who searches it hopes to find")
    verdict: Literal["keep", "remove"]
    too_close_to: str | None = Field(default=None, description="Only when removed: the mood tag that stays and that a buyer would be just as happy with")


class StrictReview(BaseModel):
    """A FillingReview with two other checks: every tag is pointed to in the image, and one goes only
    when the model says what is there instead; and of two moods that are too close only one stays.
    Written out in full, because the order of the fields is the order the model works in."""
    least: ClassVar[int] = AT_LEAST
    what_i_see: str = Field(description="From the image alone, the most obvious things first: what is drawn, any lettering, the marks, layout, scale and color story")
    checks: list[PointedCheck] = Field(description="One per tag, in the order given")
    moods: list[MoodCheck] = Field(default_factory=list, description="One per mood tag that stays, every pair compared")
    missing: list[SeenWord] = Field(default_factory=list, description="Up to 4 words a buyer sees at first glance that the listing doesn't have; often empty")
    title_words: list[TitleWord] = Field(default_factory=list, description="Every word or fixed term of the title, in order")
    title_fix: TitleFix | None = Field(default=None, description="Null when every title word is kept and nothing important is missing")
    short_lists: list[ShortList] = Field(default_factory=list, description="One entry per category left with fewer than 3 tags; empty when there is none")

    def as_review(self) -> "Review":
        name = lambda t: t.strip().lower()
        checks = []
        for c in self.checks:
            where, instead = said(c.where), said(c.instead)
            plainer = said(getattr(c, "plainer", None))
            gone = bool(instead) and (c.verdict == "remove" or not where)  # nothing to point to, and something else there
            if not gone and plainer and c.verdict == "remove":
                gone, instead = True, f"{where or 'what is there'} shows {plainer} just as well"
            checks.append(TagCheck(tag=c.tag, evidence=instead if gone else where or "nothing pointed to, and not said what is there instead", verdict="remove" if gone else "keep"))
        staying = {name(m.tag) for m in self.moods} - {name(c.tag) for c in checks if c.verdict == "remove"}
        for m in self.moods:
            other = name(m.too_close_to or "")
            if m.verdict == "remove" and other != name(m.tag) and {other, name(m.tag)} <= staying:  # never both of a pair
                staying.discard(name(m.tag))
                checks.append(TagCheck(tag=m.tag, evidence=f"a buyer would be just as happy with {other}", verdict="remove"))
        return Review(
            what_i_see=self.what_i_see, checks=checks, title_words=self.title_words, title_fix=self.title_fix,
            missing=[Addition(category=m.category, tag=m.tag, evidence=m.where) for m in self.missing],
        )


class NarrowCheck(BaseModel):
    tag: str = Field(description="The tag, exactly as given")
    where: str = Field(description="The thing in the image that shows it, or 'none' after a second look")
    plainer: str | None = Field(default=None, description="Only for a narrow word: the plainer word the same thing shows just as well, or null when only this word fits")
    instead: str | None = Field(default=None, description="Only when where is none or the tag is wrong: what you do see in the place where the tag should show")
    verdict: Literal["keep", "remove"]


class DescriptionClaim(BaseModel):
    claim: str = Field(description="The words of the description that name a thing in the design, as written there")
    where: str = Field(description="The thing in the image that shows it, or 'none'")


class CarefulReview(StrictReview):
    """A StrictReview that also asks whether a plainer word would do, checks the description,
    and brings short lists to 4."""
    least: ClassVar[int] = 4
    checks: list[NarrowCheck] = Field(description="One per tag, in the order given")
    description_claims: list[DescriptionClaim] = Field(default_factory=list, description="One per thing the description says is in the design")
    description_fix: str | None = Field(default=None, description="The whole corrected description, or null when every claim has a where")


class AnsweredCheck(BaseModel):
    tag: str = Field(description="The tag, exactly as given")
    where: str = Field(description="The thing in the image that shows it, or 'none' after a second look")
    plainer: str = Field(description="For every tag: the plainer word the same thing in the image shows just as well, or 'none'")
    instead: str | None = Field(default=None, description="Only when where is none or the tag is wrong: what you do see in the place where the tag should show")
    verdict: Literal["keep", "remove"]


class FullReview(CarefulReview):
    """A CarefulReview whose new questions can't be skipped: in reviewer_v10's run the model left
    description_claims empty on all 8 listings and gave 2 plainer words for about 320 tags."""
    checks: list[AnsweredCheck] = Field(description="One per tag, in the order given")
    description_claims: list[DescriptionClaim] = Field(min_length=1, description="One per thing the description says is in the design, at least one")


FILLS = (FillingReview, StrictReview, CarefulReview, FullReview)  # these bring short lists up themselves, to their `least`


def answer_schema(prompt: str) -> type[BaseModel]:
    """Prompts that ask for `proof` get the stricter answer format, with `short_lists` when they ask for those."""
    if "`description_claims`: always at least one" in prompt:
        return FullReview
    if "`description_fix`" in prompt:
        return CarefulReview
    if "`instead`" in prompt:
        return StrictReview
    if "`proof`" not in prompt:
        return Review
    return FillingReview if "`short_lists`" in prompt else ObviousReview


class Fill(BaseModel):
    what_i_see: str = Field(description="From the image alone: what is drawn, the marks, layout, scale and palette")
    candidates: list[Addition] = Field(description="Approved words true of the design for each short category, the truest first, up to 5 per category")


class ObviousCandidate(BaseModel):
    category: Literal["theme", "style", "pattern", "mood", "color", "technique", "use"]
    tag: str
    where: str = Field(description="The place in the image where it shows")


class ObviousFill(BaseModel):
    """The answer to a refill prompt that asks for `where`: no number to reach, often empty."""
    what_i_see: str = Field(description="From the image alone, the most obvious things first: what is drawn, the marks, layout, scale and color story")
    candidates: list[ObviousCandidate] = Field(default_factory=list, description="Approved words for the short categories that a buyer sees at first glance, the most obvious first; often empty")

    def as_fill(self) -> "Fill":
        return Fill(what_i_see=self.what_i_see, candidates=[Addition(category=a.category, tag=a.tag, evidence=a.where) for a in self.candidates])


def only_obvious(prompt: str) -> bool:
    """Refill prompts that ask for `where` add only what can be pointed to."""
    return "`where`" in prompt


def load_approved() -> dict[str, list[str]]:
    """{category: the words the second look may put in}"""
    approved = {c: [] for c in FREE_TEXT_CATEGORIES if c != "subject"}
    with VOCABULARY.open() as f:
        for row in csv.DictReader(f):
            if row["category"] in approved and row["skipped"] != "true" and row["term"] not in NEVER_TAGS:
                approved[row["category"]].append(row["term"])
    approved["technique"] = [t for t in approved["technique"] if t not in RISKY_TECHNIQUES]
    return approved


def with_approved(prompt: str, categories: list[str] | None = None) -> str:
    """The prompt with the approved words (of these categories) in place of {approved}."""
    return prompt.replace("{approved}", "\n".join(f"- {c}: {', '.join(ts)}" for c, ts in load_approved().items() if not categories or c in categories))


def listing_text(listing: dict, schema: type[BaseModel]) -> str:
    """What the model gets to read. reviewer_v10 and before never saw the description, and counted
    tags that code takes out anyway."""
    full = issubclass(schema, FullReview)
    out = set(code_removals(listing)) if full else set()
    tags = {c: [t for t in listing["tags"][c] if t not in out] for c in FREE_TEXT_CATEGORIES}
    text = f"Audience: {listing['audience']}\nTitle: {listing['title']}\n"
    if full:
        return text + f"Description: {listing['description']}\nTags:\n{json.dumps(tags, indent=1)}\n\nCheck every tag, then every title word, the short lists, and the description."
    return text + f"Tags:\n{json.dumps(tags, indent=1)}\n\nCheck every tag, then every title word."


def review_listing(client, model, prompt: str, record: dict, temperature: float) -> tuple[Review | ObviousReview, dict]:
    schema = answer_schema(prompt)
    text = listing_text(record["listing"], schema)
    extra = {"model": model} if model else {}
    review, completion = client.chat.completions.create_with_completion(
        **extra,
        response_model=schema,
        max_retries=2,
        temperature=temperature,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": [instructor.Image.from_path(record["image"]), text]},
        ],
    )
    return review, completion.usage.model_dump() if getattr(completion, "usage", None) else {}


def wanted(listing: dict, category: str) -> int:
    """How many tags a category should reach when it is short."""
    return TEXTURE_AT_LEAST if category == "technique" and "textured solid" in listing["tags"]["pattern"] else AT_LEAST


def short_lists(listing: dict) -> list[str]:
    """Categories with fewer tags than wanted(). Not subject (see add_subjects), and
    not a list a solid leaves empty on purpose, or the pattern list of a plain solid (there is
    nothing more to say than solid)."""
    tags = listing["tags"]
    solid = bool({"solid", "textured solid"} & set(tags["pattern"]))
    skip = {"subject", "pattern"} if "solid" in tags["pattern"] and "textured solid" not in tags["pattern"] else {"subject"}
    return [c for c in FREE_TEXT_CATEGORIES if c not in skip and len(tags[c]) < wanted(listing, c) and (tags[c] or not solid)]


def fill_listing(client, model, prompt: str, record: dict, listing: dict, what: dict, temperature: float) -> tuple[Fill, dict]:
    """Ask once more, only about the short lists. `prompt` still has its {approved} slot."""
    short = short_lists(listing)
    out = [c["removed"] for c in what["changes"] if c.get("removed")]
    obvious = only_obvious(prompt)
    needs = "\n".join(f"- {c}" if obvious else f"- {c}: has {len(listing['tags'][c])}, needs {wanted(listing, c) - len(listing['tags'][c])} more" for c in short)
    tags = {c: listing["tags"][c] for c in FREE_TEXT_CATEGORIES}
    text = f"Audience: {listing['audience']}\nTitle: {listing['title']}\nTags:\n{json.dumps(tags, indent=1)}\nTaken out: {', '.join(out) or 'nothing'}\n\nShort categories:\n{needs}"
    extra = {"model": model} if model else {}
    fill, completion = client.chat.completions.create_with_completion(
        **extra,
        response_model=ObviousFill if obvious else Fill,
        max_retries=2,
        temperature=temperature,
        messages=[
            {"role": "system", "content": with_approved(prompt, short)},
            {"role": "user", "content": [instructor.Image.from_path(record["image"]), text]},
        ],
    )
    return fill.as_fill() if obvious else fill, completion.usage.model_dump() if getattr(completion, "usage", None) else {}


def apply_fill(listing: dict, what: dict, fill: Fill, vocabulary: set[str]) -> tuple[dict, dict]:
    """Add the candidates that pass every check until each short list is long enough."""
    approved, short = load_approved(), short_lists(listing)
    gone = {c["removed"] for c in what["changes"] if c.get("removed")}
    current, changes, refused = listing, [], []
    for a in fill.candidates:
        tag, c = a.tag.strip().lower(), a.category
        if c not in short or len(current["tags"][c]) >= wanted(current, c):
            continue
        candidate = with_tag(current, c, tag, a.evidence)
        if tag in gone:
            why = "just removed"
        elif tag not in approved[c]:
            why = f"not an approved {c} word"
        elif a.evidence.strip().lower().rstrip(".") in ("", "none"):
            why = "nothing in the image was given for it"
        else:
            why = problem(tag, c, current, vocabulary) or clash(candidate)
        if why:
            refused.append({"tag": tag, "why": f"not filled in: {why}"})
            continue
        current = candidate
        changes.append({"category": c, "removed": None, "added": tag, "why": a.evidence, "by": "fill"})
    return current, {**what, "changes": what["changes"] + changes, "refused": what["refused"] + refused, "still_short": short_lists(current)}


def under_least(listing: dict, least: int = AT_LEAST) -> list[str]:
    """Categories with fewer than `least` tags, without the lists a solid keeps short on purpose."""
    tags = listing["tags"]
    skip = {"subject", "theme"} if "textured solid" in tags["pattern"] else {"subject", "theme", "pattern", "technique"} if "solid" in tags["pattern"] else set()
    return [c for c in FREE_TEXT_CATEGORIES if c not in skip and len(tags[c]) < least]


def add_obvious(listing: dict, what: dict, answer: FillingReview | StrictReview, vocabulary: set[str]) -> tuple[dict, dict]:
    """The obvious words: first what short lists need to reach the review's `least`, then the other missing ones,
    up to MAX_MISSING in all for the missing ones. What stays short is kept in `still_short`, with the reason."""
    approved = load_approved()
    gone = {c["removed"] for c in what["changes"] if c.get("removed")}
    solid = bool({"solid", "textured solid"} & set(listing["tags"]["pattern"]))
    missing = [] if solid else answer.missing[:MAX_MISSING]
    current, changes, refused, dropped_words = listing, [], [], {}

    def add(a: SeenWord, by: str) -> None:
        nonlocal current
        tag, c = a.tag.strip().lower(), a.category
        if tag in current["tags"][c]:
            return
        candidate = with_tag(current, c, tag, a.where)
        if tag in gone:
            why = "just removed"
        elif c in approved and tag not in approved[c]:
            why = f"not an approved {c} word"
        elif a.where.strip().lower().rstrip(".") in ("", "none"):
            why = "no place in the image was given for it"
        else:
            why = problem(tag, c, current, vocabulary) or clash(candidate)
        if why:
            refused.append({"tag": tag, "why": f"not added ({by}): {why}"})
            dropped_words.setdefault(c, []).append(f"{tag}: {why}")
            return
        current = candidate
        changes.append({"category": c, "removed": None, "added": tag, "why": a.where, "by": by})

    started = under_least(current, answer.least)
    for a in missing:
        add(a, "missing")
    for short in answer.short_lists:
        for a in short.words:
            if a.category == short.category and a.category in under_least(current, answer.least):
                add(a, "short list")
    reasons = {s.category: s.why_short for s in answer.short_lists}
    still = [
        {"category": c, "tags": current["tags"][c], "reason": reasons.get(c) or ("" if c in reasons else "the second look didn't notice it was short"), "refused": dropped_words.get(c, [])}
        for c in under_least(current, answer.least)
    ]
    return current, {**what, "changes": what["changes"] + changes, "refused": what["refused"] + refused, "was_short": started, "still_short": still}


def fix_description(listing: dict, what: dict, answer: CarefulReview) -> tuple[dict, dict]:
    """The corrected description, only when a claim in the old one isn't in the image."""
    wrong = [c.claim for c in answer.description_claims if not said(c.where)]
    new = said(answer.description_fix)
    if not new or new == listing["description"]:
        return listing, what | ({"refused": what["refused"] + [{"description": "", "why": f"no correction given for: {', '.join(wrong)}"}]} if wrong else {})
    why = "" if wrong else "every claim was found in the image"
    why = why or (f"longer than {DESCRIPTION_MAX_CHARS} characters" if len(new) > DESCRIPTION_MAX_CHARS else clash({**listing, "description": new}))
    if why:
        return listing, {**what, "refused": what["refused"] + [{"description": new, "why": why}]}
    change = {"description_before": listing["description"], "description": new, "why": f"not in the image: {', '.join(wrong)}"}
    return {**listing, "description": new}, {**what, "changes": what["changes"] + [change]}


def add_subjects(listing: dict, what: dict, review: Review, vocabulary: set[str]) -> tuple[dict, dict]:
    """Subject words from the review until there are SUBJECTS_WANTED, most of them specific and
    at least one broad (rubric D3). Nothing is taken out; solids keep their empty list."""
    tags = listing["tags"]
    if {"solid", "textured solid"} & set(tags["pattern"]):
        return listing, what
    broad = {t.strip().lower() for t in review.broad_subjects}
    gone = {c["removed"] for c in what["changes"] if c.get("removed")}
    current, changes, refused, waiting = listing, [], [], list(review.more_subjects)
    while waiting:
        have = current["tags"]["subject"]
        n = sum(t in broad for t in have)
        if not n:
            kind = "broad"
        elif len(have) < SUBJECTS_WANTED or len(have) - n <= n:
            kind = "specific"
        else:
            break
        a = next((w for w in waiting if w.kind == kind), None)
        if not a:  # no broad word on offer: still fill with specific ones
            if kind == "specific" or len(have) >= SUBJECTS_WANTED or not (a := next((w for w in waiting if w.kind == "specific"), None)):
                break
        waiting.remove(a)
        tag = a.tag.strip().lower()
        candidate = with_tag(current, "subject", tag, a.evidence)
        if tag in gone:
            why = "just removed"
        elif a.evidence.strip().lower().rstrip(".") in ("", "none"):
            why = "nothing in the image was given for it"
        else:
            why = problem(tag, "subject", current, vocabulary) or clash(candidate)
        if why:
            refused.append({"tag": tag, "why": f"not added to subject: {why}"})
            continue
        current = candidate
        if a.kind == "broad":
            broad.add(tag)
        changes.append({"category": "subject", "removed": None, "added": tag, "why": a.evidence, "by": "subjects"})
    return current, {**what, "changes": what["changes"] + changes, "refused": what["refused"] + refused}


def add_missing(listing: dict, what: dict, review: Review, vocabulary: set[str]) -> tuple[dict, dict]:
    """The obvious words the listing lacks, also in a category that is already long enough.
    Approved words only, except for subject. Solids have their own rules and are left alone."""
    if {"solid", "textured solid"} & set(listing["tags"]["pattern"]):
        return listing, what
    approved = load_approved()
    gone = {c["removed"] for c in what["changes"] if c.get("removed")}
    current, changes, refused = listing, [], []
    for a in review.missing[:MAX_MISSING]:
        tag, c = a.tag.strip().lower(), a.category
        candidate = with_tag(current, c, tag, a.evidence)
        if tag in gone:
            why = "just removed"
        elif c in approved and tag not in approved[c]:
            why = f"not an approved {c} word"
        elif a.evidence.strip().lower().rstrip(".") in ("", "none"):
            why = "nothing in the image was given for it"
        else:
            why = problem(tag, c, current, vocabulary) or clash(candidate)
        if why:
            refused.append({"tag": tag, "why": f"not added as missing: {why}"})
            continue
        current = candidate
        changes.append({"category": c, "removed": None, "added": tag, "why": a.evidence, "by": "missing"})
    return current, {**what, "changes": what["changes"] + changes, "refused": what["refused"] + refused}


def decades(text: str) -> set[str]:
    """The decades a title or tag names: "Mod 60's" and "swinging sixties" both give 1960s."""
    found = set(words(text.lower().replace("'s", "s").replace("\u2019s", "s")))
    return {name for name, forms in DECADES.items() if forms & found}


def same_word(a: str, b: str) -> bool:
    """The same word, or its plural (stripe, stripes; dress, dresses)."""
    short, long = sorted((" ".join(words(a)), " ".join(words(b))), key=len)  # valentine's day = valentines day
    return short == long or long in (short + "s", short + "es") or (short.endswith("y") and long == short[:-1] + "ies")


def repeats(tag: str, listing: dict) -> str:
    """What the title or another tag already says in the same or other words, or ""."""
    group = {w for g in SAME_THING if any(same_word(tag, w) for w in g) for w in g}
    title = words(listing["title"])
    phrases = {" ".join(title[i:j]) for i in range(len(title)) for j in range(i + 1, min(i + 3, len(title)) + 1)}
    for said in phrases:
        if any(same_word(said, w) for w in group | {tag}) or (" " not in said and any(same_word(said, w) for w in words(tag)) and len(said) > 2):
            return f"the title says {said}"
    for other in (t for ts in listing["tags"].values() for t in ts):
        if any(same_word(other, w) for w in group | {tag}):
            return f"{other} is already a tag"
        a, b = sorted((set(words(tag)), set(words(other))), key=len)
        if a < b and not {" ".join(words(tag)), " ".join(words(other))} & set(SPOONFLOWER_COLORS) and "solid" not in a:
            return f"{other} is already a tag"
    return ""


def problem(tag: str, category: str, listing: dict, vocabulary: set[str]) -> str:
    """Why a new tag can't be used, or "" when it can (the rules the schema doesn't check)."""
    broad = category == "color" and tag in SPOONFLOWER_COLORS  # a listing needs one, even when the title names it
    said = "" if broad else repeats(tag, listing)
    if said:
        return f"repeats: {said}"
    have = {t for ts in listing["tags"].values() for t in ts} | set(words(listing["title"]))
    against = next((w for pair in CONTRADICT if tag in pair for w in pair - {tag} if w in have), None)
    if against:
        return f"contradicts {against}"
    if decades(tag) & decades(listing["title"]):
        return "the decade is in the title"
    if category == "mood" and any(tag in g and g & set(listing["tags"]["mood"]) for g in MOOD_GROUPS):
        return "equally close mood"
    if tag not in vocabulary and any(tag == p or tag.endswith(" " + p) for p in PRODUCT_WORDS):
        return "product word"
    return ""


def clash(listing: dict) -> str:
    """Why the listing breaks a schema rule, or "". Empty categories don't count here:
    apply_review() refills those at the end."""
    trial = json.loads(json.dumps(listing))
    for c in FREE_TEXT_CATEGORIES:
        trial["tags"][c] = trial["tags"][c] or [f"empty-{c}"]
    if not set(trial["tags"]["color"]) & set(SPOONFLOWER_COLORS):
        trial["tags"]["color"].append("blue")
    try:
        Listing.model_validate(trial)
        return ""
    except ValidationError as e:
        return e.errors()[0]["msg"]


def without(listing: dict, tags: set[str]) -> dict:
    new = json.loads(json.dumps(listing))
    for c in FREE_TEXT_CATEGORIES:
        new["tags"][c] = [t for t in new["tags"][c] if t not in tags]
    new["tag_rationale"] = [r for r in new["tag_rationale"] if r["tag"] not in tags]
    return new


def with_tag(listing: dict, category: str, tag: str, why: str) -> dict:
    new = json.loads(json.dumps(listing))
    new["tags"][category].append(tag)
    new["tag_rationale"].append({"tag": tag, "why": why})
    return new


def code_removals(listing: dict) -> dict[str, str]:
    """{tag: why} for what code can judge without the image: never-searched words, the
    second of two equally close moods, a decade the title already names in other words."""
    tags = listing["tags"]
    out = {t: "never searched" for c in FREE_TEXT_CATEGORIES for t in tags[c] if t in NEVER_TAGS}
    for group in MOOD_GROUPS:
        out |= {t: "equally close mood" for t in [m for m in tags["mood"] if m in group][1:]}
    title = decades(listing["title"])
    out |= {t: "the decade is in the title" for c in FREE_TEXT_CATEGORIES for t in tags[c] if decades(t) & title}
    return out


TITLE_MIN_WORDS = 3  # a title isn't cut shorter than this
TITLE_MAX_NEW = 3  # words one review may add to a title


def title_problem(listing: dict, new: str, wrong: set[str] | None = None) -> str:
    """Why the new title can't be used, or "". `wrong` holds the stems of the title words
    the review found wrong: only those may go, and up to TITLE_MAX_NEW words may come in.
    Without it (reviewer_v4 and before) the title may differ by one word."""
    solid = bool({"solid", "textured solid"} & set(listing["tags"]["pattern"]))
    if wrong is None:
        if solid:
            return "a solid keeps its title"
        a, b = Counter(listing["title"].lower().split()), Counter(new.lower().split())
        if sum((b - a).values()) != 1 or sum((a - b).values()) > 1:
            return "changes more than one word"
        return clash({**listing, "title": new})
    a, b = Counter(map(stem, words(listing["title"]))), Counter(map(stem, words(new)))
    gone, added = a - b, b - a
    if not gone and not added:
        return "changes nothing"
    if set(gone) - wrong:
        return f"drops words that were not found wrong: {', '.join(sorted(set(gone) - wrong))}"
    if back := set(added) & wrong:
        return f"brings back a wrong word: {', '.join(sorted(back))}"
    if sum(added.values()) > TITLE_MAX_NEW:
        return f"adds more than {TITLE_MAX_NEW} words"
    if len(words(new)) < TITLE_MIN_WORDS:
        return "too short"
    colors = {stem(w) for t in load_approved()["color"] for w in words(t)}
    if solid and set(added) - colors:
        return "a solid's title may only change its shade names"
    last = [stem(w) for w in words(new)]
    others = {stem(w) for c, ts in load_approved().items() if c != "color" for t in ts for w in words(t)}
    if not solid and any(w in colors - others and any(x not in colors for x in last[last.index(w) :]) for w in added):
        return "a color must come last"
    return clash({**listing, "title": new})


def without_filler(title: str, old: str, vocabulary: set[str]) -> str:
    """The title without the in, with, and, the or for that a correction brought in (rubric D5),
    except inside a fixed term (arts and crafts)."""
    keep, low = set(old.lower().split()), title.lower().split()
    for term in (t.split() for t in {*vocabulary, *FILLER_TERMS} if set(t.split()) & set(FILLER)):
        for i in range(len(low) - len(term) + 1):
            if low[i : i + len(term)] == term:
                keep |= {i + n for n in range(len(term))}
    return " ".join(w for i, w in enumerate(title.split()) if low[i] not in FILLER or low[i] in keep or i in keep)


def dropped(title: str, wrong: set[str]) -> str:
    """The title without its wrong words."""
    return " ".join(w for w in title.split() if not {stem(x) for x in words(w)} & wrong)


def apply_review(listing: dict, review: Review, vocabulary: set[str]) -> tuple[dict, dict]:
    """(new listing, what happened). First everything wrong comes out, then the new title,
    swaps and additions go in one by one, each refused if it isn't approved or breaks a
    rule, and last a category left empty gets one of its own tags back."""
    approved = load_approved()
    category = {t: c for c in FREE_TEXT_CATEGORIES for t in listing["tags"][c]}
    removed = code_removals(listing)
    by_code, refused, changes, swaps, took_from = set(removed), [], [], [], set()
    for check in review.checks:
        tag = check.tag.strip().lower()
        if check.verdict == "keep" or tag in removed:
            continue
        if tag not in category or tag in ("solid", "textured solid"):
            refused.append({"tag": tag, "why": "not in the listing" if tag not in category else "the solid rules need it"})
        else:
            removed[tag] = check.evidence
            new = (check.replacement or "").strip().lower()
            shows = (check.replacement_evidence or "").strip()
            if new and shows.lower().rstrip(".") in ("", "none"):
                refused.append({"tag": new, "why": f"not swapped in for {tag}: nothing in the image was given for it"})
            elif new:
                swaps.append((new, category[tag], tag, shows))
    lost = {category[t] for t in removed}
    current = without(listing, set(removed))

    wrong = {stem(w) for t in review.title_words if t.verdict == "remove" for w in words(t.term)} if review.title_words else None
    if wrong:  # a word that is also part of a term to keep stays (Art Deco, Pop Art)
        wrong -= {stem(w) for t in review.title_words if t.verdict == "keep" for w in words(t.term)}
    offers = [(without_filler(review.title_fix.title.strip(), current["title"], vocabulary), review.title_fix.problem)] if review.title_fix else []
    if wrong:  # when the corrected title can't be used, the wrong words still go if enough is left
        offers.append((dropped(current["title"], wrong), "wrong title words dropped"))
    new_subjects = [a.tag for a in review.missing[:MAX_MISSING] if a.category == "subject" and a.evidence.strip().lower().rstrip(".") not in ("", "none")]
    for title, reason in offers:
        why = title_problem(current, title, wrong)
        added = set(words(title)) - set(words(current["title"]))
        known = {w for t in [t for ts in approved.values() for t in ts] + [t for ts in current["tags"].values() for t in ts] + new_subjects for w in words(t)}
        if not why and not {stem(w) for w in added} <= {stem(w) for w in known}:
            why = "the new word is neither approved nor one of the listing's tags"
        if why:
            refused.append({"title": title, "why": why})
        else:
            added = {stem(w) for w in words(title)} - {stem(w) for w in words(current["title"])}
            new_decades = decades(title) - decades(current["title"])
            solid = bool({"solid", "textured solid"} & set(current["tags"]["pattern"]))
            repeats = {
                t for t in category
                if t not in removed and not (solid and category[t] in ("color", "pattern", "technique")) and t not in SPOONFLOWER_COLORS and (added & {stem(w) for w in words(t)} or decades(t) & new_decades)
            }
            changes.append({"title_before": current["title"], "title": title, "why": reason})
            current = without({**current, "title": title}, repeats)
            removed |= {t: "now in the title" for t in repeats}
            took_from = {category[t] for t in repeats}
            break

    used = {}
    for tag, c, old, evidence in swaps + [(a.tag.strip().lower(), a.category, None, a.evidence) for a in review.add]:
        candidate = with_tag(current, c, tag, evidence)  # the judge reads this note, so it says what shows the tag
        if tag in removed:
            why = "just removed"
        elif c in approved and tag not in approved[c]:
            why = f"not an approved {c} word"
        elif not old and len(current["tags"][c]) >= (TECHNIQUE_ADD_BELOW if c == "technique" else ADD_BELOW):
            why = f"{c} has enough tags"
        elif not old and c not in ("pattern", "technique") and c not in lost | took_from:
            why = f"nothing was removed from {c}"
        else:
            why = problem(tag, c, current, vocabulary) or clash(candidate)
        if why:
            refused.append({"tag": tag, "why": f"not {'swapped in for ' + old if old else 'added'}: {why}"})
            continue
        current = candidate
        if old:
            used[old] = tag
        else:
            changes.append({"category": c, "removed": None, "added": tag, "why": evidence})

    # a listing can't have an empty category or no broad color: give back one of its own tags
    for c in FREE_TEXT_CATEGORIES:
        broad = c == "color" and not set(current["tags"][c]) & set(SPOONFLOWER_COLORS)
        if listing["tags"][c] and (not current["tags"][c] or broad):
            back = [t for t in listing["tags"][c] if not broad or t in SPOONFLOWER_COLORS]
            if not back:
                continue
            tag = next((t for t in back if t not in by_code and removed.get(t) != "now in the title"), back[0])
            current = with_tag(current, c, tag, next((n["why"] for n in listing["tag_rationale"] if n["tag"] == tag), ""))
            removed.pop(tag)
            refused.append({"tag": tag, "why": f"kept: {c} would be left without a tag it needs"})
    changes = [{"category": category[t], "removed": t, "added": used.get(t), "why": why, "by": "code" if t in by_code else "reviewer"} for t, why in removed.items()] + changes

    checked = {c.tag.strip().lower() for c in review.checks}
    return current, {
        "what_i_see": review.what_i_see, "changes": changes, "refused": refused,
        "not_checked": [t for t in category if t not in checked and t not in by_code],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--only", help="only these <category>/<slot>, comma-separated (e.g. florals/2,kids/35)")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--prompt", default=DEFAULT_REVIEW_PROMPT)
    ap.add_argument("--fill", default=DEFAULT_FILL_PROMPT, help="prompt that tops up short lists; '' to skip it")
    ap.add_argument("--temperature", type=float, default=DEFAULT_REVIEW_TEMPERATURE)
    ap.add_argument("--workers", type=int, default=5, help="listings handled at the same time")
    ap.add_argument("--note", default="")
    args = ap.parse_args()

    records = [json.loads(line) for line in (args.run / "items.jsonl").open()]
    records = [r for r in records if r["status"] == "ok"]
    if args.only:
        names = set(args.only.split(","))
        records = [r for r in records if r["trace_id"].split("/", 1)[1] in names]
    if not records:
        raise SystemExit("nothing to review")

    if answer_schema(load_prompt(args.prompt)) in FILLS:
        args.fill = ""  # this second look fills short lists itself

    run_id = f"{args.run.name}+{args.prompt}_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out = args.run.parent / run_id
    out.mkdir()
    info = {
        "run_id": run_id, "started": now(), "note": args.note, "step": "review", "reviews": args.run.name, "prompt": args.prompt, "fill_prompt": args.fill,
        "model": args.model, "temperature": args.temperature, "images": len(records), "git": git_state(),
    }
    (out / "run.json").write_text(json.dumps(info, indent=2))
    (out / "schema.json").write_text(json.dumps(answer_schema(load_prompt(args.prompt)).model_json_schema(), indent=1))
    (client, model), prompt, vocabulary = make_client(args.model), with_approved(load_prompt(args.prompt)), load_vocabulary()
    fill_prompt = load_prompt(args.fill) if args.fill else ""

    def work(record: dict) -> dict:
        """One trace record: retries rate limits, network errors and malformed answers with backoff."""
        name = record["trace_id"].split("/", 1)[1]
        new = {k: record[k] for k in ("image", "category")} | {
            "trace_id": f"{run_id}/{name}", "reviews": record["trace_id"], "prompt": args.prompt, "model": args.model, "temperature": args.temperature,
        }
        for attempt in range(3):
            try:
                answer, usage = review_listing(client, model, prompt, record, args.temperature)
                review = answer.as_review() if isinstance(answer, (ObviousReview, StrictReview)) else answer
                listing, what = apply_review(record["listing"], review, vocabulary)
                if isinstance(answer, FILLS):
                    listing, what = add_obvious(listing, what, answer, vocabulary)
                    if isinstance(answer, CarefulReview):
                        listing, what = fix_description(listing, what, answer)
                else:
                    listing, what = add_missing(listing, what, review, vocabulary)
                    listing, what = add_subjects(listing, what, review, vocabulary)
                extra = {}
                if fill_prompt and short_lists(listing):
                    fill, more = fill_listing(client, model, fill_prompt, record, listing, what, args.temperature)
                    listing, what = apply_fill(listing, what, fill, vocabulary)
                    extra = {"raw_fill": fill.model_dump(), "fill_usage": more}
                    usage = usage | {"cost": (usage.get("cost") or 0) + (more.get("cost") or 0)}
                return new | {"timestamp": now(), "status": "ok", "listing": listing, "review": what, "raw_review": review.model_dump(), "usage": usage} | ({"raw_answer": answer.model_dump()} if answer is not review else {}) | extra
            except Exception as e:  # noqa: BLE001 - one bad answer must not stop the run
                error = f"{type(e).__name__}: {e}"[:2000]
                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
        return new | {"timestamp": now(), "status": "failed", "error": error}

    done = []
    with (out / "items.jsonl").open("a") as log, ThreadPoolExecutor(args.workers) as pool:
        for i, job in enumerate(as_completed([pool.submit(work, r) for r in records]), 1):
            record = job.result()
            done.append(record)
            log.write(json.dumps(record) + "\n")  # saved as each one finishes
            log.flush()
            print(f"[{i}/{len(records)}] {record['trace_id'].split('/', 1)[1]} {record['status']}", flush=True)
    order = {r["trace_id"]: n for n, r in enumerate(records)}
    done.sort(key=lambda r: order[r["reviews"]])
    (out / "items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in done))
    ok = [r for r in done if r["status"] == "ok"]
    cost = sum((r["usage"].get("cost") or 0) for r in ok)
    info |= {"finished": now(), "ok": len(ok), "failed": len(done) - len(ok), "cost": round(cost, 4)}
    if answer_schema(load_prompt(args.prompt)) in FILLS:
        info["short_lists"] = {"found": sum(len(r["review"]["was_short"]) for r in ok), "still_short": {r["trace_id"].split("/", 1)[1]: r["review"]["still_short"] for r in ok if r["review"]["still_short"]}}
        left = [(n, s) for n, ss in info["short_lists"]["still_short"].items() for s in ss]
        least = answer_schema(load_prompt(args.prompt)).least
        print(f"lists under {least} tags: {info['short_lists']['found']} found, {info['short_lists']['found'] - len(left)} brought to {least}, {len(left)} still short")
        for n, s in left:
            print(f"  {n} {s['category']} ({', '.join(s['tags']) or 'empty'}): {s['reason'] or 'no reason given'}" + (f" [refused {'; '.join(s['refused'])}]" if s["refused"] else ""))
    (out / "run.json").write_text(json.dumps(info, indent=2))
    print(f"done: {len(ok)} ok, {len(done) - len(ok)} failed, {sum(len(r['review']['changes']) for r in ok)} tags changed, ${cost:.2f} -> {out}")


if __name__ == "__main__":
    main()
