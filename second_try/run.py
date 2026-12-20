"""Step 1 for the second try (iteration_log.md): its own copy of src/pattern_tagger/run.py.
Only takes tagger_2_* prompts and only writes to second_try/runs/.

    python -m second_try.run data/synthetic/images_294 --prompt tagger_2_next --only 2,3,5

Images can sit in one folder per category, the pattern type (data/synthetic/images/florals/...);
the folder name becomes the item's category. Images directly in the folder get
category "uncategorized".

Output, in second_try/runs/<prompt>_<model>_<time>/ (never overwritten):
  run.json     what produced this run: date, prompt, model, temperature, image set, git commit
  schema.json  the listing schema sent to the model with the prompt
  items.jsonl  one trace record per image: trace_id, image, category, prompt, model,
               timestamp, status, raw response, parsed listing, token usage, error
Later steps add their own files next to these (gate results, human and judge labels),
keyed by trace_id.
"""

import argparse
import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from .schema import Listing
from .tagger import DEFAULT_MODEL, DEFAULT_PROMPT, DEFAULT_TEMPERATURE, load_prompt, make_client, tag_image

IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp"}


def git_state() -> dict:
    def git(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return ""

    return {"commit": git("rev-parse", "--short", "HEAD"), "uncommitted_changes": bool(git("status", "--porcelain"))}


def find_images(folder: Path) -> list[tuple[Path, str]]:
    """(image, category) pairs. The category is the subfolder name, if any."""
    found = []
    for p in sorted(folder.rglob("*")):
        if p.suffix.lower() in IMAGE_TYPES:
            category = p.parent.name if p.parent != folder else "uncategorized"
            found.append((p, category))
    return found


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("images", type=Path)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--prompt", default=DEFAULT_PROMPT)
    ap.add_argument("--temperature", type=float, default=DEFAULT_TEMPERATURE)
    ap.add_argument("--limit", type=int, help="only the first N images")
    ap.add_argument("--only", help="only these image names, comma-separated (e.g. 22,29,40)")
    ap.add_argument("--workers", type=int, default=5, help="listings handled at the same time")
    ap.add_argument("--note", default="", help="why this run exists, e.g. 'baseline' or 'iteration 3'")
    args = ap.parse_args()
    if not args.prompt.startswith("tagger_2_"):
        raise SystemExit("second_try is for tagger_2_* prompts; first-try prompts run with pattern_tagger.run")

    images = find_images(args.images)
    if args.only:
        names = set(args.only.split(","))
        images = [(p, c) for p, c in images if p.stem in names]
    images = images[: args.limit]
    if not images:
        raise SystemExit(f"no images in {args.images}")

    run_id = f"{args.prompt}_{args.model.replace('/', '-')}_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out = Path("second_try/runs") / run_id
    out.mkdir(parents=True)
    (out / "run.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "started": now(),
                "note": args.note,
                "step": "generation",
                "prompt": args.prompt,
                "model": args.model,
                "temperature": args.temperature,
                "image_folder": str(args.images),
                "images": len(images),
                "git": git_state(),
            },
            indent=2,
        )
    )

    # the schema is sent to the model too, so keep the one this run used
    (out / "schema.json").write_text(json.dumps(Listing.model_json_schema(), indent=1))

    (client, model), prompt = make_client(args.model), load_prompt(args.prompt)
    def tag(path: Path, category: str) -> dict:
        """One trace record: retries rate limits and network errors with backoff."""
        record = {
            "trace_id": f"{run_id}/{category}/{path.stem}",
            "image": str(path),
            "category": category,
            "prompt": args.prompt,
            "model": args.model,
            "temperature": args.temperature,
        }
        for attempt in range(3):
            try:
                listing, raw, usage = tag_image(client, path, prompt, model, args.temperature)
                return record | {"timestamp": now(), "status": "ok", "raw_response": raw, "listing": listing.model_dump(), "usage": usage}
            except Exception as e:  # noqa: BLE001 - one bad image must not stop the run
                error = f"{type(e).__name__}: {e}"[:2000]
                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
        return record | {"timestamp": now(), "status": "failed", "error": error}

    records = []
    with (out / "items.jsonl").open("a") as log, ThreadPoolExecutor(args.workers) as pool:
        for i, job in enumerate(as_completed([pool.submit(tag, p, c) for p, c in images]), 1):
            record = job.result()
            records.append(record)
            log.write(json.dumps(record) + "\n")  # saved as each one finishes
            log.flush()
            print(f"[{i}/{len(images)}] {record['trace_id'].split('/', 1)[1]} {record['status']}", flush=True)
    order = {str(p): n for n, (p, _) in enumerate(images)}
    records.sort(key=lambda r: order[r["image"]])
    (out / "items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
    ok = sum(r["status"] == "ok" for r in records)
    failed = len(records) - ok

    run = json.loads((out / "run.json").read_text())
    run |= {"finished": now(), "ok": ok, "failed": failed}
    (out / "run.json").write_text(json.dumps(run, indent=2))
    print(f"done: {ok} ok, {failed} failed -> {out}")


if __name__ == "__main__":
    main()
