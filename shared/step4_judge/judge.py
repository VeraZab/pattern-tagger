"""Step 4: the LLM judge grades a run's listings on the rubric's 7 dimensions.

    python -m shared.step4_judge.judge second_try/runs/<run_id> --labels shared/step3_human_labels/baseline_human.json
    python -m shared.step4_judge.judge second_try/runs/<run_id> --only florals/2,kids/35

It grades the listings the human labeled (--labels), the ones named (--only), or all.
The judge sees the image and the listing. judge_v1 also saw what the design was made
as (--made-as); from judge_v2 on it doesn't, since no dimension uses it (rubric v2.3). It runs on a different model family than the tagger, so it doesn't
grade its own writing, and at a lower temperature.

Output, in the run folder (never overwritten):
  judge_<prompt>_<model>_<time>.json   run info and items keyed by trace_id, in the human
                                       label format: D1..D7 {pass, reason, close_call},
                                       D1.bad_tags, overall, usage
The file holds the judge's own grades. score.py turns them into the official score.
"""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import instructor
from pydantic import BaseModel, Field

from shared.common import git_state, make_client
from shared.step5_analysis.score import official

PROMPTS = Path(__file__).parent / "prompts"

DEFAULT_JUDGE_MODEL = "fal/anthropic/claude-sonnet-5.5"
DEFAULT_JUDGE_PROMPT = "judge_v5"
DEFAULT_JUDGE_TEMPERATURE = 0.0  # below the tagger's 0.7
RUBRIC = "v2.7"  # the rubric version the judge prompt is written from
DIMENSIONS = ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]
GRADED_FIELDS = ["design_summary", "audience", "title", "tags", "description", "tag_rationale", "ip_risk"]


class Grade(BaseModel):
    reason: str = Field(description="Why, written before deciding. A fail names the exact words that fail it.")
    passed: bool
    close_call: bool = Field(description="True when it could reasonably go either way")


class D1Grade(Grade):
    bad_tags: list[str] = Field(description="Every tag that fails D1, exactly as written in the listing; empty when D1 passes")


class Judgement(BaseModel):
    D1: D1Grade
    D2: Grade
    D3: Grade
    D4: Grade
    D5: Grade
    D6: Grade
    D7: Grade


def made_as(image: str) -> dict:
    """What the design was generated as, from the image's json (synthetic set only)."""
    meta = Path(image).with_suffix(".json")
    if not meta.exists():
        return {}
    m = json.loads(meta.read_text())
    return {"pattern type": m.get("pattern_type"), "intended style": m.get("style"), "intended audience": m.get("audience")}


def judge_listing(client, model, prompt: str, record: dict, temperature: float, with_made_as: bool = False) -> tuple[Judgement, dict]:
    listing = {k: record["listing"][k] for k in GRADED_FIELDS}
    text = "Listing:\n" + json.dumps(listing, indent=1) + "\n\nGrade this listing."
    if with_made_as:  # judge_v1 only
        text = "Made as: " + json.dumps(made_as(record["image"])) + "\n\n" + text
    extra = {"model": model} if model else {}
    result, completion = client.chat.completions.create_with_completion(
        **extra,
        response_model=Judgement,
        max_retries=2,
        temperature=temperature,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": [instructor.Image.from_path(record["image"]), text]},
        ],
    )
    usage = completion.usage.model_dump() if getattr(completion, "usage", None) else {}
    return result, usage


def to_label(j: Judgement) -> dict:
    out = {}
    for d in DIMENSIONS:
        g = getattr(j, d)
        out[d] = {"pass": g.passed, "reason": g.reason, "close_call": g.close_call}
    out["D1"]["bad_tags"] = j.D1.bad_tags
    out["overall"] = all(out[d]["pass"] for d in DIMENSIONS)
    return out


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path)
    ap.add_argument("--labels", type=Path, help="grade only the listings in this human label file")
    ap.add_argument("--only", help="only these <category>/<slot>, comma-separated (e.g. florals/2,kids/35)")
    ap.add_argument("--model", default=DEFAULT_JUDGE_MODEL)
    ap.add_argument("--prompt", default=DEFAULT_JUDGE_PROMPT)
    ap.add_argument("--temperature", type=float, default=DEFAULT_JUDGE_TEMPERATURE)
    ap.add_argument("--workers", type=int, default=5, help="listings handled at the same time")
    ap.add_argument("--note", default="")
    ap.add_argument("--made-as", action="store_true", help="also send what the design was made as (judge_v1 did)")
    args = ap.parse_args()

    records = [json.loads(line) for line in (args.run / "items.jsonl").open()]
    records = [r for r in records if r["status"] == "ok"]
    if args.labels:
        wanted = set(json.loads(args.labels.read_text())["items"])
        records = [r for r in records if r["trace_id"] in wanted]
    if args.only:
        names = set(args.only.split(","))
        records = [r for r in records if r["trace_id"].split("/", 1)[1] in names]
    if not records:
        raise SystemExit("nothing to judge")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out = args.run / f"judge_{args.prompt}_{args.model.replace('/', '-')}_{stamp}.json"
    result = {
        "run": args.run.name, "labeler": "judge", "rubric": RUBRIC, "prompt": args.prompt, "model": args.model,
        "temperature": args.temperature, "made_as": args.made_as, "note": args.note, "started": now(), "git": git_state(), "items": {}, "failed": {},
    }
    (client, model), prompt = make_client(args.model), (PROMPTS / f"{args.prompt}.txt").read_text()
    cost = 0.0
    def grade(r: dict) -> tuple[dict | None, str]:
        """(label, error): retries rate limits, network errors and malformed answers with backoff."""
        for attempt in range(3):
            try:
                j, usage = judge_listing(client, model, prompt, r, args.temperature, args.made_as)
                return to_label(j) | {"usage": usage}, ""
            except Exception as e:  # noqa: BLE001 - one bad answer must not stop the run
                error = f"{type(e).__name__}: {e}"[:2000]
                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
        return None, error

    with ThreadPoolExecutor(args.workers) as pool:
        jobs = {pool.submit(grade, r): r["trace_id"] for r in records}
        for i, job in enumerate(as_completed(jobs), 1):
            trace_id, (label, error) = jobs[job], job.result()
            name = trace_id.split("/", 1)[1]
            if label:
                result["items"][trace_id] = label
                cost += label["usage"].get("cost") or 0
                print(f"[{i}/{len(records)}] {name} {'pass' if official(label)['overall'] else 'fail'}", flush=True)
            else:
                result["failed"][trace_id] = error
                print(f"[{i}/{len(records)}] {name} FAILED: {error.split(':')[0]}", flush=True)
            out.write_text(json.dumps(result, indent=1))  # saved after every listing
    order = {r["trace_id"]: n for n, r in enumerate(records)}
    result["items"] = dict(sorted(result["items"].items(), key=lambda x: order[x[0]]))
    result |= {"finished": now(), "cost": round(cost, 4)}
    out.write_text(json.dumps(result, indent=1))
    passed = sum(official(g)["overall"] for g in result["items"].values())
    print(f"done: {len(result['items'])} graded, {passed} pass, {len(result['failed'])} failed, ${cost:.2f} -> {out}")


if __name__ == "__main__":
    main()
