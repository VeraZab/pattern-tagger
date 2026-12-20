"""Step 8: compare a benchmark run with the author's gold listings.

    python -m shared.step5_analysis.gold second_try/runs/<run_id> --gold data/benchmark/gold_wip.json --before data/benchmark/old_tags.json

Gold holds the words the author thinks of first, not a complete list. So this counts how
many of them the tagger also found; extra tagger words never count against it
(first_try/plan.md, "How gold is used").

- a gold tag is found when its words stand together in the title or in one tag, in any category
- gold words: every different word of the gold title and tags, counted once, found anywhere
- words match exactly or as a plural (gate.stem)
- the author's old tags (the "before") are scored the same way. They have no title here
  and are fewer, so the tagger is also scored on its tags alone, and the tag counts are shown
- the tagger's Spoonflower styles count as tags too: it may not write minimal again as a
  style tag. Gold's own Spoonflower styles and audience are reported apart
"""

import argparse
import json
from pathlib import Path

from shared.step2_gate.gate import FILLER, FREE_TEXT_CATEGORIES, stem, words


def stems(text: str) -> list[str]:
    return [stem(w) for w in words(text)]


def has(tag: str, texts: list[str]) -> bool:
    """The tag's words stand together, in order, in one of the texts."""
    t = stems(tag)
    return any(t == s[i : i + len(t)] for s in map(stems, texts) for i in range(len(s) - len(t) + 1))


def gold_words(gold: dict) -> set[str]:
    texts = [gold["title"], *(t for c in FREE_TEXT_CATEGORIES for t in gold["tags"][c])]
    return {stem(w) for text in texts for w in words(text) if w not in FILLER}


def compare(gold: dict, title: str, tags: list[str]) -> dict:
    """Which gold tags and words one listing has."""
    texts = [title, *tags] if title else tags
    mine = {s for text in texts for s in stems(text)}
    want = gold_words(gold)
    return {
        "tags": {c: {t: has(t, texts) for t in gold["tags"][c]} for c in FREE_TEXT_CATEGORIES},
        "words_found": sorted(want & mine), "words_missed": sorted(want - mine), "tag_count": len(tags),
    }


def summary(results: dict[str, dict]) -> dict:
    def share(hits: list[bool]) -> dict:
        return {"found": sum(hits), "of": len(hits), "share": round(sum(hits) / len(hits), 3) if hits else None}

    by_category = {c: share([v for r in results.values() for v in r["tags"][c].values()]) for c in FREE_TEXT_CATEGORIES}
    found = sum(len(r["words_found"]) for r in results.values())
    total = found + sum(len(r["words_missed"]) for r in results.values())
    return {
        "designs": len(results), "by_category": by_category,
        "all_tags": share([v for r in results.values() for c in FREE_TEXT_CATEGORIES for v in r["tags"][c].values()]),
        "all_words": {"found": found, "of": total, "share": round(found / total, 3) if total else None},
        "tags_per_listing": round(sum(r["tag_count"] for r in results.values()) / len(results), 1) if results else None,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--gold", type=Path, required=True)
    ap.add_argument("--before", type=Path, help="the author's old tags: {design id: [tags]}")
    ap.add_argument("--out", type=Path, help="default: gold_<run id>.json next to the gold file")
    args = ap.parse_args()

    gold = {k: g for k, g in json.loads(args.gold.read_text()).items() if g.get("done")}
    listings = {Path(r["image"]).stem: r["listing"] for r in map(json.loads, (args.run / "items.jsonl").open()) if r["status"] == "ok"}
    ids = [i for i in gold if i in listings]
    if not ids:
        raise SystemExit("no design is in both the run and the gold file")
    if missing := sorted(set(gold) - set(listings)):
        print("in gold but not in the run:", ", ".join(missing))
    flat = {i: [t for ts in listings[i]["tags"].values() for t in ts] for i in ids}  # with the Spoonflower styles: they are tags too

    rows = {
        "tagger": {i: compare(gold[i], listings[i]["title"], flat[i]) for i in ids},
        "tagger, tags only": {i: compare(gold[i], "", flat[i]) for i in ids},
    }
    if args.before:
        before = json.loads(args.before.read_text())
        both = [i for i in ids if i in before]
        if len(both) < len(ids):
            print("no old tags for:", ", ".join(i for i in ids if i not in before))
        rows["old tags"] = {i: compare(gold[i], "", before[i]) for i in both}
    out = {name: summary(r) for name, r in rows.items()}
    out["audience_same"] = sum(gold[i]["audience"] == listings[i]["audience"] for i in ids)
    out["main_style_shared"] = sum(gold[i]["sfs"][0] in listings[i]["tags"]["spoonflower_style"] for i in ids if gold[i]["sfs"])
    out["details"] = rows

    def show(s: dict) -> str:
        return f"{s['share']:.0%} ({s['found']}/{s['of']})" if s["of"] else "-"

    print(f"{len(ids)} designs\n" + f"{'share of gold found':<22}" + "".join(f"{n:>22}" for n in rows))
    for label, pick in [(c, lambda s, c=c: s["by_category"][c]) for c in FREE_TEXT_CATEGORIES] + [("all gold tags", lambda s: s["all_tags"]), ("all gold words", lambda s: s["all_words"])]:
        print(f"{label:<22}" + "".join(f"{show(pick(out[n])):>22}" for n in rows))
    print(f"{'tags per listing':<22}" + "".join(f"{out[n]['tags_per_listing']:>22}" for n in rows))
    print(f"same audience: {out['audience_same']} of {len(ids)}; gold's main Spoonflower style chosen: {out['main_style_shared']} of {len(ids)}")
    path = args.out or args.gold.parent / f"gold_{args.run.name}.json"
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("saved", path)


if __name__ == "__main__":
    main()
