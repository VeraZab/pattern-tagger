"""The official score of a second-try run (iteration_log.md): its own copy of src/pattern_tagger/score.py, same rules.

    python -m second_try.score                        every second-try run the judge graded
    python -m second_try.score second_try/runs/<run_id>   one run

The author allowed vector and flat as tags on 2026-12-19, after the judge
prompt was frozen with a rule against them (monoline was allowed for a few hours and is
banned again). The prompt stays frozen. Instead, these two words are taken out of D1's bad tags here, in code, the same way for every
version, so versions can still be compared. A listing that failed D1 only for them
passes D1. Saved grade files are never changed.

The code can't tell when one of these words is untrue of a design (flat on a
watercolor); a human spot-check has to catch that.

The second score, "with rulings", also drops the complaints the author overruled on single
listings. The first try's rulings (`data/labels/rulings.json`) are only read here; new ones go
in `second_try/rulings.json`, which the first try never reads. It is only complete for runs whose fails were all
ruled on.
"""

import json
import sys
from pathlib import Path

ALLOWED_LATER = {"vector", "flat"}
RULINGS = Path("data/labels/rulings.json")  # the first try's: read, never written
RULINGS_2 = Path("second_try/rulings.json")
DIMENSIONS = ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]


def official(grade: dict) -> dict:
    """One listing's grade with the allowed words no longer counted as bad tags."""
    bad = grade["D1"].get("bad_tags", [])
    left = [t for t in bad if t not in ALLOWED_LATER]
    if len(left) == len(bad):
        return grade
    d1 = grade["D1"] | {"bad_tags": left, "pass": grade["D1"]["pass"] or not left, "allowed_later": [t for t in bad if t in ALLOWED_LATER]}
    out = grade | {"D1": d1}
    return out | {"overall": all(out[d]["pass"] for d in DIMENSIONS)}


def grades(run: Path, prompt: str = "judge_v5", raw: bool = False) -> dict[str, dict]:
    """All of a run's grades from one judge prompt, keyed by trace_id; a later file wins."""
    items: dict[str, dict] = {}
    for f in sorted(run.glob(f"judge_{prompt}_*.json")):
        items |= json.loads(f.read_text())["items"]
    return items if raw else {k: official(v) for k, v in items.items()}


def with_rulings(run: Path) -> dict[str, dict]:
    """A run's official grades, without the complaints the author overruled."""
    rulings = {"tags": {}, "complaints": []}
    for f in (RULINGS, RULINGS_2):  # a later ruling on the same design and word wins
        if f.exists():
            r = json.loads(f.read_text())
            rulings = {"tags": rulings["tags"] | r["tags"], "complaints": rulings["complaints"] + r["complaints"]}
    wrong_rule = {(c["design"], c["dimension"]) for c in rulings["complaints"] if c["run"] == run.name and c["v"] == "wrong"}
    out = {}
    for key, g in grades(run).items():
        design = key.split("/", 1)[1]
        new = {d: g[d] | {"pass": True} if (design, d) in wrong_rule else g[d] for d in DIMENSIONS}
        bad = g["D1"].get("bad_tags", [])
        left = [t for t in bad if rulings["tags"].get(f"{design}|{t}", {}).get("v") != "wrong"]
        if len(left) < len(bad):
            new["D1"] = g["D1"] | {"bad_tags": left, "pass": not left}
        out[key] = g | new | {"overall": g["overall"] or all(new[d]["pass"] for d in DIMENSIONS)}
    return out


def main() -> None:
    runs = [Path(a) for a in sys.argv[1:]] or sorted(p for p in Path("second_try/runs").glob("*") if list(p.glob("judge_judge_v5_*.json")))
    for run in runs:
        before, after = grades(run, raw=True), grades(run)
        if not after:
            print(f"{run.name}: no judge_v5 grades")
            continue
        n, b, a = len(after), sum(g["overall"] for g in before.values()), sum(g["overall"] for g in after.values())
        r = sum(g["overall"] for g in with_rulings(run).values())
        print(f"{run.name}: {a} of {n} pass ({a / n:.0%})" + (f", {b} before the rule" if a != b else "") + (f", {r} with the author's rulings so far" if r != a else ""))
        print("   " + "  ".join(f"{d} {sum(g[d]['pass'] for g in after.values())}" for d in DIMENSIONS))


if __name__ == "__main__":
    main()
