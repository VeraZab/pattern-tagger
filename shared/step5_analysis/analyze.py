"""Step 5: compare the judge with the human labels, per dimension, and chart it.

    python -m shared.step5_analysis.analyze shared/step3_human_labels/baseline_human.json second_try/runs/<run_id>/judge_<...>.json

Prints, per dimension: agreement (share of listings where judge and human give the same
pass/fail), Cohen's kappa (agreement beyond chance; low when one side almost always
passes), the human and judge fail counts, and the disagreements. Also the bad tags per
listing (D1) on both sides and how many of the human's bad tags the judge named.
Saves agreement_<judge file stem>.png and a .json summary next to the judge file.
"""

import argparse
import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import seaborn as sns  # noqa: E402

DIMENSIONS = ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]
NAMES = {"D1": "true, useful", "D2": "classification", "D3": "specific and general", "D4": "consistency",
         "D5": "title", "D6": "description", "D7": "IP safety"}
TARGET = 0.8  # Phase A goal: at least 80% agreement on every dimension


def kappa(a: list[bool], b: list[bool]) -> float | None:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)


def compare(human: dict, judge: dict) -> dict:
    shared = [t for t in human["items"] if t in judge["items"]]
    out = {"listings": len(shared), "dimensions": {}}
    for d in DIMENSIONS + ["overall"]:
        h = [human["items"][t][d]["pass"] if d != "overall" else human["items"][t]["overall"] for t in shared]
        j = [judge["items"][t][d]["pass"] if d != "overall" else judge["items"][t]["overall"] for t in shared]
        k = kappa(h, j)
        out["dimensions"][d] = {
            "agreement": round(sum(x == y for x, y in zip(h, j)) / len(shared), 3),
            "kappa": None if k is None else round(k, 2),
            "human_fails": h.count(False),
            "judge_fails": j.count(False),
            "judge_fails_human_passes": [t.split("/", 1)[1] for t, x, y in zip(shared, h, j) if x and not y],
            "judge_passes_human_fails": [t.split("/", 1)[1] for t, x, y in zip(shared, h, j) if y and not x],
        }
    hb = [human["items"][t]["D1"].get("bad_tags", []) for t in shared]
    jb = [judge["items"][t]["D1"].get("bad_tags", []) for t in shared]
    found = sum(len(set(x) & set(y)) for x, y in zip(hb, jb))
    out["bad_tags"] = {
        "human_total": sum(map(len, hb)), "judge_total": sum(map(len, jb)),
        "human_median": statistics.median(map(len, hb)), "judge_median": statistics.median(map(len, jb)),
        "human_bad_tags_the_judge_named": found,
    }
    return out


def chart(summary: dict, title: str, path: Path) -> None:
    sns.set_theme(style="whitegrid")
    dims = DIMENSIONS
    vals = [summary["dimensions"][d]["agreement"] * 100 for d in dims]
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ["#639922" if v >= TARGET * 100 else "#e24b4a" for v in vals]
    ax.bar([f"{d}\n{NAMES[d]}" for d in dims], vals, color=colors)
    ax.axhline(TARGET * 100, color="#444441", linestyle="--", linewidth=1)
    ax.text(len(dims) - 0.5, TARGET * 100 + 1.5, "80% goal", ha="right", fontsize=9, color="#444441")
    for i, d in enumerate(dims):
        s = summary["dimensions"][d]
        ax.text(i, vals[i] + 1.5, f"{vals[i]:.0f}%", ha="center", fontsize=9)
        ax.text(i, 3, f"fails\nyou {s['human_fails']}\njudge {s['judge_fails']}", ha="center", fontsize=7, color="white")
    ax.set_ylim(0, 105)
    ax.set_ylabel("judge agrees with human (%)")
    ax.set_title(title, fontsize=11)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("human", type=Path)
    ap.add_argument("judge", type=Path)
    args = ap.parse_args()
    human, judge = json.loads(args.human.read_text()), json.loads(args.judge.read_text())
    summary = compare(human, judge)
    summary |= {"human_file": str(args.human), "judge_file": str(args.judge), "judge_prompt": judge.get("prompt"),
                "judge_model": judge.get("model")}
    stem = args.judge.with_suffix("")
    (stem.parent / f"agreement_{stem.name}.json").write_text(json.dumps(summary, indent=1))
    chart(summary, f"Judge vs human, {judge.get('prompt')} ({summary['listings']} listings)",
          stem.parent / f"agreement_{stem.name}.png")
    print(f"{'':4}{'agree':>7}{'kappa':>7}{'you':>5}{'judge':>7}  disagreements")
    for d, s in summary["dimensions"].items():
        k = "-" if s["kappa"] is None else f"{s['kappa']:.2f}"
        dis = [f"+{x}" for x in s["judge_fails_human_passes"]] + [f"-{x}" for x in s["judge_passes_human_fails"]]
        print(f"{d:8}{s['agreement']:>6.0%}{k:>7}{s['human_fails']:>5}{s['judge_fails']:>7}  {' '.join(dis)}")
    print("(+ judge fails, you passed; - judge passes, you failed)")
    print("bad tags:", summary["bad_tags"])


if __name__ == "__main__":
    main()
