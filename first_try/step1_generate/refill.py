"""Try another refill prompt on a finished second-look run, without paying for the tagger
or the second look again.

The second look's answers are saved in the run, so code replays them for free up to the
point where the refill starts. Only listings with a short list go to the model. Listings
that come out the same as before keep their grades; the rest are printed, ready for
`python -m shared.step4_judge.judge <new run> --only ...`.

Usage:
  python -m first_try.step1_generate.refill first_try/runs/<run>+reviewer_v6_<time> --fill fill_v3 --dry-run
  python -m first_try.step1_generate.refill first_try/runs/<run>+reviewer_v6_<time> --fill fill_v3 --workers 2
"""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from .review import (
    DEFAULT_REVIEW_TEMPERATURE, Fill, Review, add_missing, add_subjects, apply_fill, apply_review, fill_listing,
    git_state, load_vocabulary, now, short_lists,
)
from .tagger import DEFAULT_MODEL, load_prompt, make_client


def rows(run: Path) -> list[dict]:
    return [json.loads(line) for line in (run / "items.jsonl").open()]


def before_refill(tagged: dict, raw_review: dict, vocabulary: set[str]) -> tuple[dict, dict]:
    """The listing as the second look left it, replayed from its saved answer."""
    review = Review.model_validate(raw_review)
    listing, what = apply_review(tagged["listing"], review, vocabulary)
    listing, what = add_missing(listing, what, review, vocabulary)
    return add_subjects(listing, what, review, vocabulary)


def same(a: dict, b: dict) -> bool:
    return a["title"] == b["title"] and a["tags"] == b["tags"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path, help="a finished second-look run")
    ap.add_argument("--fill", required=True, help="the refill prompt to try")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--note", default="")
    ap.add_argument("--dry-run", action="store_true", help="only list what would go to the model; costs nothing")
    args = ap.parse_args()

    info, vocabulary = json.loads((args.run / "run.json").read_text()), load_vocabulary()
    old = [r for r in rows(args.run) if r["status"] == "ok"]
    tagged = {r["trace_id"]: r for r in rows(args.run.parent / info["reviews"])}
    work = []
    for r in old:
        listing, what = before_refill(tagged[r["reviews"]], r["raw_review"], vocabulary)
        check = apply_fill(listing, what, Fill.model_validate(r["raw_fill"]), vocabulary)[0] if r.get("raw_fill") else listing
        if not same(check, r["listing"]):  # the code changed since that run, so a replay would mix two changes
            raise SystemExit(f"{r['trace_id']}: replaying the saved answers doesn't give the saved listing")
        work.append((r, listing, what, short_lists(listing)))
    print(f"{len(work)} listings replayed, all the same as saved; {sum(bool(w[3]) for w in work)} need a refill")
    for r, _, _, short in work:
        if short:
            print(f"  {r['trace_id'].split('/', 1)[1]}: {', '.join(short)}")
    if args.dry_run:
        return

    run_id = f"{args.run.name.rsplit('_', 1)[0]}+{args.fill}_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out = args.run.parent / run_id
    out.mkdir()
    (client, model), prompt = make_client(args.model), load_prompt(args.fill)

    def one(job: tuple) -> dict:
        r, listing, what, short = job
        new = {k: v for k, v in r.items() if k not in ("raw_fill", "fill_usage")} | {"trace_id": f"{run_id}/{r['trace_id'].split('/', 1)[1]}"}
        if not short:
            return new | {"usage": {"cost": 0}}
        for attempt in range(4):
            try:
                fill, usage = fill_listing(client, model, prompt, tagged[r["reviews"]], listing, what, DEFAULT_REVIEW_TEMPERATURE)
                done, changes = apply_fill(listing, what, fill, vocabulary)
                return new | {"timestamp": now(), "listing": done, "review": changes, "raw_fill": fill.model_dump(), "fill_usage": usage, "usage": usage}
            except Exception as e:  # noqa: BLE001 - one bad answer must not stop the run
                error = f"{type(e).__name__}: {e}"[:2000]
                time.sleep(10 * (attempt + 1))
        return new | {"timestamp": now(), "status": "failed", "error": error}

    with ThreadPoolExecutor(args.workers) as pool:
        done = list(pool.map(one, work))
    (out / "items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in done))
    failed = [r for r in done if r["status"] != "ok"]
    cost = sum((r["usage"].get("cost") or 0) for r in done if r["status"] == "ok")
    info |= {
        "run_id": run_id, "note": args.note, "step": "refill", "refills": args.run.name, "fill_prompt": args.fill, "finished": now(),
        "ok": len(done) - len(failed), "failed": len(failed), "cost": round(cost, 4), "git": git_state(),
    }
    (out / "run.json").write_text(json.dumps(info, indent=2))

    # an unchanged listing keeps its grade: the judge can vary, and that isn't the refill's doing
    grades, files = {}, sorted(args.run.glob("judge_judge_*.json"))
    for f in files:
        grades |= json.loads(f.read_text())["items"]
    kept = {n["trace_id"]: grades[r["trace_id"]] for n, r in zip(done, old) if n["status"] == "ok" and same(n["listing"], r["listing"]) and r["trace_id"] in grades}
    if kept:
        base = json.loads(files[0].read_text())
        base |= {"run": run_id, "note": f"grades kept from {args.run.name}: these listings didn't change", "items": kept, "failed": {}, "cost": 0}
        (out / files[0].name.replace(".json", "_kept.json")).write_text(json.dumps(base, indent=1))
    todo = [n["trace_id"].split("/", 1)[1] for n in done if n["status"] == "ok" and n["trace_id"] not in kept]
    print(f"{len(failed)} failed, ${cost:.2f}, {len(kept)} grades kept -> {out}\nto grade: {','.join(todo) or 'nothing'}")


if __name__ == "__main__":
    main()
