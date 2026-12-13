"""Step 1: run the tagger over a folder of images and log one trace record per image.

    python -m pattern_tagger.run data/synthetic/images
    python -m pattern_tagger.run data/synthetic/images --prompt tagger_a_v1 --limit 5

Images can sit in one folder per category, the pattern type (data/synthetic/images/florals/...);
the folder name becomes the item's category. Images directly in the folder get
category "uncategorized".

Output, in data/runs/<prompt>_<model>_<time>/ (never overwritten):
  run.json     what produced this run: date, prompt, model, temperature, image set, git commit
  items.jsonl  one trace record per image: trace_id, image, category, prompt, model,
               timestamp, status, raw response, parsed listing, token usage, error
Later steps add their own files next to these (gate results, human and judge labels),
keyed by trace_id.
"""

import argparse
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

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
    ap.add_argument("--pause", type=float, default=1.0, help="seconds between calls (rate limiting)")
    ap.add_argument("--note", default="", help="why this run exists, e.g. 'baseline' or 'iteration 3'")
    args = ap.parse_args()

    images = find_images(args.images)[: args.limit]
    if not images:
        raise SystemExit(f"no images in {args.images}")

    run_id = f"{args.prompt}_{args.model.replace('/', '-')}_{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    out = Path("data/runs") / run_id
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

    (client, model), prompt = make_client(args.model), load_prompt(args.prompt)
    ok = failed = 0
    with (out / "items.jsonl").open("a") as log:
        for i, (path, category) in enumerate(images, 1):
            record = {
                "trace_id": f"{run_id}/{category}/{path.stem}",
                "image": str(path),
                "category": category,
                "prompt": args.prompt,
                "model": args.model,
                "temperature": args.temperature,
            }
            for attempt in range(3):  # retry rate limits and network errors with backoff
                try:
                    listing, raw, usage = tag_image(client, path, prompt, model, args.temperature)
                    record |= {"timestamp": now(), "status": "ok", "raw_response": raw, "listing": listing.model_dump(), "usage": usage}
                    ok += 1
                    print(f"[{i}/{len(images)}] {category}/{path.name} ok")
                    break
                except Exception as e:  # noqa: BLE001 - one bad image must not stop the run
                    if attempt == 2:
                        record |= {"timestamp": now(), "status": "failed", "error": f"{type(e).__name__}: {e}"[:2000]}
                        failed += 1
                        print(f"[{i}/{len(images)}] {category}/{path.name} FAILED: {type(e).__name__}")
                    else:
                        time.sleep(5 * (attempt + 1))
            log.write(json.dumps(record) + "\n")
            log.flush()
            time.sleep(args.pause)

    run = json.loads((out / "run.json").read_text())
    run |= {"finished": now(), "ok": ok, "failed": failed}
    (out / "run.json").write_text(json.dumps(run, indent=2))
    print(f"done: {ok} ok, {failed} failed -> {out}")


if __name__ == "__main__":
    main()
