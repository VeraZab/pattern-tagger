"""The listing schema for the second try (iteration_log.md), used by the tagger_2_* prompts.

It started as a copy of the schema tagger_a_v3 ran with, word for word (the descriptions are sent to the
model), with none of the checks added later (never-searched words, a tag inside another tag). Changed since:
the `technique` and `pattern` descriptions (tagger_2_v4), and no target number of tags for those two (tagger_2_v5). No words
handed out by default (`use`, `style`, the title's use word, bracketed examples: tagger_2_v6). In tagger_2_v7:
`subject` with about 5 as a guide, and no other word for a shape that is already a pattern tag. In tagger_2_v8:
the subject's general word has to fit what's drawn, not almost any design. In tagger_2_v9 (taken out
again, it didn't help): no more specific than the design shows. In tagger_2_v10: each tag checked
against the design_summary. In tagger_2_v11: `mood` with about 5 as a guide, and no mood examples. In tagger_2_v12 (not kept: tagger_2_v13 starts from tagger_2_v11):
when two moods are the same feeling, with three worked examples in the prompt. In tagger_2_v13:
before stopping short of about 5 in pattern and subject, add the plain true words. In tagger_2_v14:
tagger_2_v12's same-feeling mood rule, back on top of tagger_2_v13. In tagger_2_v15:
`technique` only words for a distinctive feature buyers would explicitly look for, a hand-made look
included, with no general word or plainer words to fill it up. In tagger_2_v16: no
crisp-art description: crisp art gets clean lines and graphic; and every true distinctive technique word instead of one
being enough. In tagger_2_v17: `mood` with about 3 as a guide; accent wall only on a
design that makes a statement; a title names what equally prominent subjects share. In tagger_2_v18, the judge's rules the
prompt never stated clearly: which subjects a title names; a kind of flower, animal or print only when it is
clearly that kind; no vague or too technical word in any category; Accent Wall in a title only on a statement
design; every title word true and searched; an abstract subject is "what is drawn", not "shapes or marks". In tagger_2_v19: the audience
steers the title and tags to match the use tags, but only chooses among words true of the design. Every run saves the schema it used. The first try
keeps its own. `python -m second_try.step1_generate.schema` lists what differs from the schema saved with
the v3 run and replays v3's listings through this one.
"""

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

MAX_PER_CATEGORY = 10  # a hard cap; most categories should have about TARGET_PER_CATEGORY
TARGET_PER_CATEGORY = 5
# A plain solid (pattern tag "solid") has nothing drawn, made or evoked: subject, theme and
# technique may stay empty, and color takes their room, since the color is the design.
# A textured solid (pattern tag "textured solid": one color with only a texture, like faux
# linen) is treated the same, except that technique is required and also gets extra room,
# and theme is still used when the texture evokes one (grasscloth -> coastal).
SOLID_EMPTY_OK = ("subject", "theme", "technique")
TEXTURED_SOLID_EMPTY_OK = ("subject", "theme")
TITLE_MIN_CHARS = 3
TITLE_MAX_CHARS = 66
DESCRIPTION_MAX_CHARS = 150  # Spoonflower's limit


# Spoonflower's six broad styles (top menu: Wallpaper > Styles, Decor > Styles).
# Every design fits at least one.
SpoonflowerStyle = Literal["minimal", "classic", "whimsical", "maximal", "modern", "earthy"]

# Who the design is mainly for, following Spoonflower's product sections (Wallpaper and
# Murals vs Fabric). Every design gets exactly one, the best fit. Event buyers are covered by
# occasion words in the `use` tags (wedding, party), not by an audience.
Audience = Literal["interiors", "makers"]
AUDIENCES = {
    "interiors": "wallpaper and murals: interior designers, residential and commercial spaces",
    "makers": "fabric: quilters, sewists, crafters and small maker businesses",
}

# Spoonflower's broad colors (top menu: Fabric > Colors, Wallpaper > Colors; shop color filter).
# Every design's color tags include at least one.
SPOONFLOWER_COLORS = ("blue", "green", "pink", "black", "yellow", "white", "brown", "purple", "red", "grey", "orange")


# Every free-text category ends with this
SPELLING = (
    "Write a multi-word "
    "tag with spaces, as buyers type it (art nouveau), never with hyphens; keep a hyphen only in a word "
    "that normally has one (hand-drawn)."
)
COUNT = (
    "1 to 10 tags, usually about 5. "
    "With 2 or more, run from specific to general: the most specific true word first (unless it is "
    "already in the title), ending with a general word (chintz, then floral). Use about 5 whenever that "
    "many true, useful words a buyer would search exist, fewer only when they don't; go past 5 (up to "
    "10) only with words just as relevant; never pad with weak words (crafts, nice). " + SPELLING
)
# subject: about 5 as a guide, because filling up to 5 brought in words buyers don't type (tagger_2_v7)
SUBJECT_COUNT = (
    "1 to 10 tags. About 5 is a guide, not a quota: stop when you run out of drawn things with a name a "
    "buyer would type. Still name every drawn thing a buyer would type: before stopping short of about 5, "
    "add any drawn thing not yet named and the general name for what's drawn. "
    "With 2 or more, run from specific to general: the most specific true word first (unless it is "
    "already in the title), ending with a plain general word buyers search for what's drawn, not one that would fit "
    "almost any design. Go past 5 (up to 10) only "
    "with words just as relevant; never pad with weak words (crafts, nice). " + SPELLING
)


# mood: about 5 as a guide, because filling up to 5 brought in moods that mean the same (tagger_2_v11);
# two moods are the same feeling when a buyer would be just as happy with either (tagger_2_v12, back in tagger_2_v14);
# about 3, because most designs give 2 or 3 different feelings and about 5 brought in near-synonyms (tagger_2_v17)
MOOD_COUNT = (
    "1 to 10 tags. About 3 is a guide, not a quota: name each different feeling the design gives, and stop "
    "when the next one would be a feeling already named. "
    "Two moods are the same feeling when a buyer searching one would be just as happy with designs tagged "
    "the other: keep the one that fits best. "
    "With 2 or more, run from specific to general: the most specific true word first (unless it is "
    "already in the title), ending with a general word that is just as true. Go past 3 (up to 10) only "
    "with words just as relevant; never pad with weak words (crafts, nice). " + SPELLING
)


# pattern: no target for guesses, but the plain true words before stopping short of about 5 (tagger_2_v13)
PATTERN_COUNT = (
    "1 to 10 tags, with no target number for guesses: two true words beat five with a guess. Before stopping "
    "short of about 5, add the plain words buyers also search for this print: its broad kind, and its scale or "
    "arrangement when they stand out. "
    "With 2 or more, run from specific to general: the most specific true word first (unless it is "
    "already in the title), ending with a general word (chintz, then floral). To add more, use plainer "
    "words for the same look, never the name of a similar one; never pad with weak words (crafts, nice). " + SPELLING
)


# technique: only distinctive features, so no general word and no plainer words to fill up (tagger_2_v15)
TECHNIQUE_COUNT = (
    "1 to 10 tags, with no target number: two true words beat five with a guess. Each one a distinctive "
    "feature of this design that buyers would explicitly look for: use every one that is true and stop when "
    "there are no more; no general word is needed. Never the name of a similar technique; never pad with weak words (crafts, nice). " + SPELLING
)


def _ranked(definition: str, min_length: int = 1, count: str = COUNT) -> object:
    return Field(min_length=min_length, description=f"{definition} {count}")


class Tags(BaseModel):
    """The tags that apply most strongly to the design: 1 to 10 per category (about 5 usually; no target for guesses in pattern and
    technique, but pattern adds plain true words before stopping short; about 5 as a guide for subject, about 3 for mood), most
    relevant first. Every category needs at least one, except in a plain or textured solid (below). With 2 or more tags, a category runs
    from specific to general, ending with a general word (chintz, then floral), except technique, where every
    word has to be a distinctive feature. Words in brackets are
    examples: use one only when this design calls for it. Check each tag against the design_summary before
    writing it: keep it only if you can point to what shows it there. Every tag says something about this
    design: no word that would fit almost any design (shapes, lines, elements), and none too technical for a
    buyer to type. A kind of flower, animal or print only when the design clearly shows that kind (petals,
    leaves, scale, layout); when unsure, the broader word you are sure of."""

    subject: list[str] = _ranked(
        "What is actually drawn in the design (fox, lemon, mushroom), or what it is doing (sleeping). In an "
        "abstract design, what is drawn, named as buyers search it (arches, waves, squiggles, "
        "brushstrokes, confetti). If the plain name for a shape is already a pattern tag (stripes, polka dots), "
        "leave it there instead of finding another word for it. Only things visible in the image: no "
        "themes, settings or guesses (woodland, forest, autumn). Empty only in a plain or textured solid "
        "(pattern: solid or textured solid).",
        min_length=0,
        count=SUBJECT_COUNT,
    )
    spoonflower_style: list[SpoonflowerStyle] = Field(
        min_length=1,
        description="Which of Spoonflower's six broad styles the design fits, best fit first. At least one.",
    )
    theme: list[str] = _ranked(
        "The world the design belongs to or evokes (fox + mushroom + fern -> woodland; anchor + shell -> "
        "nautical; planets -> space). For an abstract design, what it reminds you of (terracotta arches -> "
        "desert, blue wavy lines -> coastal, navy stripes -> nautical). Empty only in a plain solid "
        "(pattern: solid), or in a textured solid whose texture evokes no theme (grasscloth -> coastal does).",
        min_length=0,
    )
    style: list[str] = _ranked(
        "The interior, decor or trend look the design suits (grandmillennial, japandi, art deco, "
        "cottagecore, boho). Not a theme or a subject. Only a look the design clearly shows in its colors, "
        "motifs or the way it's drawn; when a niche look isn't clear, a broader one you can see.",
    )
    pattern: list[str] = _ranked(
        "What kind of print the design looks like and, when it stands out, its layout, in words a buyer would "
        "search. Only what you can see in the design, and not allover (floral, stripes, damask, gingham, ditsy, "
        "toile de jouy, leopard print; "
        "solid for a plain color with nothing drawn; textured solid for one color with only a texture, like "
        "faux linen). Add a scale tag only when the scale is unusually small (micro mini, small scale) or "
        "unusually large (large scale, oversized); never tag a normal, medium scale.",
        count=PATTERN_COUNT,
    )
    mood: list[str] = _ranked(
        "The feelings the design gives, each a different one.",
        count=MOOD_COUNT,
    )
    color: list[str] = _ranked(
        "The colors as an interior designer would name them: specific color names, most dominant first "
        "(sage, terracotta, dusty rose, navy, ochre), then tone and undertone (warm, cool, muted, jewel "
        "tone, dusty). Also include at least one of Spoonflower's broad colors: blue, green, pink, black, "
        "yellow, white, brown, purple, red, grey, orange. In a plain or textured solid, color carries the "
        "listing: up to 10 tags, more shade names buyers would search for it than the title holds "
        "(pistachio, laurel, seafoam), then tone, undertone and the broad color.",
    )
    technique: list[str] = _ranked(
        "How the artwork looks made, in words a buyer would search. Only what you can see in the design, not how the file was made. Only a word for a "
        "distinctive feature of this design, one buyers would explicitly look for: not what is true of almost any "
        "design (every one is illustrated and printed), and not details such as how hard the edges are or the "
        "finish unless they are that distinctive. A look made by hand, drawn or painted, counts whenever the "
        "design really has it, since buyers look for it. Crisp, evenly colored art gets clean lines and graphic, the "
        "words buyers search for that look. The "
        "fabric is printed, so a material or craft look gets 'faux' (faux linen, faux embroidery), but a look "
        "drawn or painted by hand doesn't; a texture design "
        "(linen, grasscloth, plaster, concrete) gets a faux technique tag (faux linen, faux texture), never "
        "flat. Empty only in a plain solid (pattern: solid). In a textured solid, up to 10 tags that "
        "describe the texture (faux linen, slubby, crosshatch, nubby, heathered), since the texture is what sets "
        "it apart; each one a texture word buyers search.",
        min_length=0,
        count=TECHNIQUE_COUNT,
    )
    use: list[str] = _ranked(
        "Where or for whom buyers would use it: room, project, season, occasion or who it is for (nursery, "
        "kitchen, quilt, christmas, baby girl; blender for a basic print makers use to coordinate). Chosen "
        "from how this design looks (bold or quiet, how large, what's drawn), not a use that fits almost any. "
        "Accent wall only when the design makes a statement (bold contrast, large motifs or vivid color), never on "
        "a muted, low-contrast, tonal or small-scale one, because buyers searching it want a statement wall.",
    )

    @field_validator("*")
    @classmethod
    def clean(cls, words: list[str], info) -> list[str]:
        # Multi-word tags keep single spaces, as buyers type them ("art nouveau").
        # Spoonflower spells it grey: "gray" -> "grey".
        words = [re.sub(r"\s+", " ", w.strip().lower()) for w in words]
        words = [re.sub(r"(?<![a-z])gray(?![a-z])", "grey", w) for w in words]
        if len(words) > MAX_PER_CATEGORY:
            raise ValueError(f"{info.field_name}: at most {MAX_PER_CATEGORY} tags, got {len(words)}")
        if len(set(words)) != len(words):
            raise ValueError(f"{info.field_name}: duplicate tags")
        return words

    @field_validator("color")
    @classmethod
    def has_spoonflower_color(cls, colors: list[str]) -> list[str]:
        if not any(c in SPOONFLOWER_COLORS for c in colors):
            raise ValueError(f"color: include at least one of Spoonflower's broad colors: {', '.join(SPOONFLOWER_COLORS)}")
        return colors

    @model_validator(mode="after")
    def solid_rules(self) -> "Tags":
        if "solid" in self.pattern:
            empty_ok = SOLID_EMPTY_OK
        elif "textured solid" in self.pattern:
            empty_ok = TEXTURED_SOLID_EMPTY_OK
        else:
            empty_ok = ()
        for name in set(SOLID_EMPTY_OK) - set(empty_ok):
            if not getattr(self, name):
                who = "a plain solid" if name == "technique" else "a plain or textured solid"
                raise ValueError(f"{name}: at least one tag (only {who} may leave it empty)")
        return self

    @model_validator(mode="after")
    def no_word_twice(self) -> "Tags":
        seen: dict[str, str] = {}
        for name in type(self).model_fields:
            for w in getattr(self, name):
                if w in seen:
                    raise ValueError(f"'{w}' is in both {seen[w]} and {name}")
                seen[w] = name
        return self

    def all_words(self) -> set[str]:
        return {w for name in type(self).model_fields for w in getattr(self, name)}


class TagReason(BaseModel):
    tag: str
    why: str = Field(description="One line: why this tag fits this design")


class Listing(BaseModel):
    # Fields are in the order the model writes them: it looks first, decides who the
    # design is for, then titles, tags, and describes.
    # Supporting field (judge-only)
    design_summary: str = Field(
        description=(
            "What is visibly in the design: every drawn thing and what it is doing (a fox sleeping, leaves "
            "scattered), pattern type, colors, layout, scale. Facts only."
        )
    )
    audience: Audience = Field(
        description=(
            "The one audience who would mainly buy this design. interiors = wallpaper and murals: interior "
            "designers, residential and commercial spaces; makers = fabric: quilters, sewists, crafters and "
            "small maker businesses. Choose this before titling and tagging, and let it steer the title and tags so "
            "they tell one story with the use tags: which true words lead, and which uses fit. It only chooses "
            "among words true of the design, never adds one the design doesn't show (a style or theme because that "
            "buyer likes it), because a word chosen for the buyer instead of the design brings buyers who leave."
        )
    )
    # audience is an output field too: it steers the title and tags, choosing only among true words (tagger_2_v19), and is a segment in the analysis

    # Output fields (benchmarked)
    title: str = Field(
        min_length=TITLE_MIN_CHARS,
        max_length=TITLE_MAX_CHARS,
        description=(
            "Spoonflower design title: ideally the single most specific true word from each tag category "
            "(subject, theme, style, pattern, mood, technique, use), most relevant first, with no filler words "
            "like in, with, and, the (Cozy Cottagecore Woodland Fox Toss Watercolor Nursery). Every title word true "
            "and one buyers search, never an odd or vague one (Dimensional, Marks). For subject: the main subject, "
            "or two when two clearly lead; when more than two are equally prominent or none stands out, what they "
            "share (Woodland Animals, not Fox Bear Owl Fawn). Never more than two subjects, and never a small motif "
            "that only fills the background (dots, rings), because a buyer searching a title word expects the "
            "design to be about it. A kind of flower, animal or print only when the design clearly shows that "
            "kind; when unsure, the broader word. Add a color only "
            "when it defines the design (a black and white toile, an all-blush floral), in the word a buyer "
            "would describe it with (Blush, Navy), not necessarily one of Spoonflower's broad colors, and put it "
            "last. A use word only when the fit is really clear (Nursery on a baby "
            "animal print), never as a guess; Accent Wall only on a design that makes a statement (bold contrast, "
            "large motifs or vivid color). A plain solid's title says what it is: Plain Solid, then several "
            "shade names buyers would search for its color (Plain Solid Sage Green Eucalyptus Celadon), with no "
            "use or style words. A textured solid names the texture, then several shade names (Faux Linen "
            "Texture Olive Moss Khaki), with no use or style words. Drop the least relevant categories when they "
            "don't fit. 3 to 66 characters. No punctuation; multi-word terms keep their spaces (Mid Century "
            "Modern, Lily of the Valley), and only a word that normally has a hyphen keeps it (Hand-Drawn). "
            "Title words are not used again in the tags, except that a broad color tag may repeat a color word, "
            "and a plain or textured solid may repeat solid and its texture."
        ),
    )
    tags: Tags
    description: str = Field(
        max_length=DESCRIPTION_MAX_CHARS,
        description=(
            "Spoonflower design description for buyers: 1 or 2 natural sentences, at most 150 characters, that "
            "help buyers picture using the design. Use words the title and tags don't already use (tags say "
            "dusty rose, so the description says blush); search already matches plurals and spelling variants, "
            "so those add nothing. No keyword lists."
        ),
    )

    @field_validator("title")
    @classmethod
    def no_punctuation(cls, title: str) -> str:
        found = sorted(set(re.findall(r"[^\w -]|_", title)))
        if found:
            raise ValueError(f"title has punctuation {found}: only a hyphen inside a normally hyphenated word is allowed")
        return title

    # Supporting fields (judge-only)
    tag_rationale: list[TagReason] = Field(description="One entry per tag, in the order of the categories in tags")
    ip_risk: str = Field(description="Risky terms (trademarks, characters, brand styles, claims), or 'none' plus a reason. Never blank.")

    @field_validator("ip_risk")
    @classmethod
    def check_ip_risk(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("ip_risk must not be blank; write 'none' plus a reason")
        return v

    # Version A (baseline) gives the model no vocabulary. final_vocabulary.csv is used
    # afterwards to measure the tags (Spoonflower term share, skipped words).


V3_RUN = "shared/baseline_v3/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232"


def main() -> None:
    import json
    from pathlib import Path

    def changed(was, now, where="") -> list[str]:
        if isinstance(was, dict) and isinstance(now, dict):
            return [c for k in sorted(was.keys() | now.keys()) for c in changed(was.get(k), now.get(k), f"{where}/{k}")]
        return [] if was == now else [where]

    v3 = json.loads(Path(V3_RUN, "schema.json").read_text())
    print("differs from v3 in:", changed(v3, json.loads(json.dumps(Listing.model_json_schema()))) or "nothing")
    records = [json.loads(line) for line in Path(V3_RUN, "items.jsonl").read_text().splitlines()]
    for r in records:
        if Listing.model_validate(r["listing"]).model_dump() != r["listing"]:
            raise SystemExit(f"{r['trace_id']}: changed by the schema")
    print(f"v3 listings that pass unchanged: {len(records)} of {len(records)}")


if __name__ == "__main__":
    main()
