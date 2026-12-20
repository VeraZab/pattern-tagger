"""Step 2: the code pre-checks (rubric "Code pre-checks") on every listing of a run.

    python -m shared.step2_gate.gate second_try/runs/<run_id>

Writes second_try/runs/<run_id>/gate.jsonl, one record per trace: trace_id, passed, and the
failed checks by dimension. Failures are logged and shown as flags while labeling (not
skipped); a failed generation counts as a gate failure.
"""

import argparse
import csv
import json
import re
from pathlib import Path

from shared.baseline_v3.schema import SPOONFLOWER_COLORS

VOCABULARY = Path("data/vocabulary/final_vocabulary.csv")
PRAISE = ("beautiful", "unique", "stunning", "nice", "lovely")
PRODUCT_WORDS = ("fabric", "wallpaper", "print", "pattern", "design", "textile")
FILLER = ("in", "with", "and", "the", "for")
# Terms that need their filler word, beside the ones in final_vocabulary.csv (arts and crafts, black and white)
FILLER_TERMS = ("stars and stripes", "lily of the valley", "salt and pepper")
FREE_TEXT_CATEGORIES = ("subject", "theme", "style", "pattern", "mood", "color", "technique", "use")


def load_vocabulary(path: Path = VOCABULARY) -> set[str]:
    with path.open() as f:
        return {row["term"] for row in csv.DictReader(f)}


def stem(word: str) -> str:
    """Crude plural folding (foxes -> fox, stripes -> stripe), the same on both sides."""
    return re.sub(r"(es|s)$", "", word) if len(word) > 3 else word


def words(text: str) -> list[str]:
    """Lowercase words; an apostrophe inside a word is dropped (valentine's -> valentines)."""
    return re.findall(r"[a-z0-9]+", re.sub(r"(?<=\w)['\u2019](?=\w)", "", text.lower()))


def check(listing: dict, vocabulary: set[str]) -> dict[str, list[str]]:
    """The failed pre-checks, by dimension (empty dict = passed)."""
    tags, title, description = listing["tags"], listing["title"], listing["description"]
    fails: dict[str, list[str]] = {}

    def fail(dim: str, why: str) -> None:
        fails.setdefault(dim, []).append(why)

    # D1: subject tags are mentioned in the summary; no vague praise
    summary = {stem(w) for w in words(listing["design_summary"])}
    for tag in tags["subject"]:
        if not all(stem(w) in summary for w in words(tag)):
            fail("D1", f'subject "{tag}" is not in the design summary')
    everything = " ".join([title, description, *(t for c in FREE_TEXT_CATEGORIES for t in tags[c])]).lower()
    for word in PRAISE:
        if re.search(rf"\b{word}\b", everything):
            fail("D1", f'"{word}" is vague praise')

    # D3: no product words; no title word in a tag; no tag inside another (rubric v2.2)
    for c in FREE_TEXT_CATEGORIES:
        for tag in tags[c]:
            if tag not in vocabulary and any(tag == p or tag.endswith(" " + p) for p in PRODUCT_WORDS):
                fail("D3", f'"{tag}" is a product word')
    solid = "solid" in tags["pattern"] or "textured solid" in tags["pattern"]
    may_repeat = set(SPOONFLOWER_COLORS) | set(FILLER)
    if solid:  # a plain or textured solid may repeat solid and its texture
        may_repeat |= {"solid", "textured"} | {stem(w) for t in tags["technique"] for w in words(t)}
    sources = [("the title", words(title))] + [(f'{c} "{t}"', words(t)) for c in FREE_TEXT_CATEGORIES for t in tags[c]]
    # rubric v2.2: a title word can't be used again in a tag ...
    in_title = {stem(w) for w in words(title)} - may_repeat
    for source, ws in sources[1:]:
        for s in sorted({stem(w) for w in ws} & in_title):
            fail("D3", f'"{s}" is in the title and in {source}')
    # ... and no tag is just another tag with a word added (geometric shapes, geometric);
    # tags naming different things may share a word (powder room, living room)
    tag_sets = [(source, {stem(w) for w in ws} - may_repeat) for source, ws in sources[1:]]
    for i, (a, sa) in enumerate(tag_sets):
        for b, sb in tag_sets[i + 1 :]:
            if sa and sb and (sa <= sb or sb <= sa):
                fail("D3", f"one tag is inside another: {a} and {b}")

    # D4: not both minimal and maximal
    if {"minimal", "maximal"} <= set(tags["spoonflower_style"]):
        fail("D4", "spoonflower_style holds both minimal and maximal")

    # D5: no filler words in the title
    # a filler word that belongs to a fixed term stays (arts and crafts)
    rest = f" {title.lower()} "
    for term in (t for t in {*vocabulary, *FILLER_TERMS} if set(t.split()) & set(FILLER)):
        rest = rest.replace(f" {term} ", " ")
    filler = [w for w in rest.split() if w in FILLER]
    if filler:
        fail("D5", f"filler words in the title: {', '.join(filler)}")

    # D6: fewer than half of the description's words are title or tag words
    used = {stem(w) for _, ws in sources for w in ws}
    dw = words(description)
    if dw and 2 * sum(stem(w) in used for w in dw) >= len(dw):
        fail("D6", "half or more of the description's words are title or tag words")

    # D7: no block-list yet; IP is graded by the human and the judge
    return fails


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    args = ap.parse_args()
    vocabulary = load_vocabulary()
    records = [json.loads(line) for line in (args.run / "items.jsonl").open()]
    passed = 0
    with (args.run / "gate.jsonl").open("w") as out:
        for r in records:
            fails = check(r["listing"], vocabulary) if r["status"] == "ok" else {"generation": [r.get("error", "failed")]}
            passed += not fails
            out.write(json.dumps({"trace_id": r["trace_id"], "passed": not fails, "fails": fails}) + "\n")
    print(f"{passed} of {len(records)} passed the gate -> {args.run / 'gate.jsonl'}")


if __name__ == "__main__":
    main()
