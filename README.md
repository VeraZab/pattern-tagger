# pattern-tagger

Turns a surface-pattern design image into a Spoonflower listing: a title and
1 to 10 tags per category, about 5 usually (subject, theme, style, mood…), most relevant first,
mixing SEO terms with interior-design vocabulary. An LLM judge,
calibrated against human labels, scores each listing, and prompt corrections
then cut the failures. There are two separate tries at improving the
tagger's prompt, both from the same baseline.

Mini-Project 1 of the newline AI Accelerator (2026): the original brief
(synthetic DIY repair Q&A + LLM judge) applied to Spoonflower listings.

| Original brief | This project |
|---|---|
| Synthetic DIY repair Q&A | Synthetic pattern images → generated listings |
| 7 Q&A fields | 7 listing fields |
| 5 repair categories (20% each) | 5 pattern types (20% each) |
| 6 quality dimensions | 7 listing dimensions |
| Public benchmark dataset | ~50 of the author's real designs + gold tags |

## Where everything is

| Folder | What it is |
|---|---|
| **`second_try/`** | **The current work.** Its own prompt, code, runs and log, starting from the v3 baseline |
| `shared/` | What both tries are built on and measured with: baseline, rubric, human labels, judge, scoring. Frozen |
| `first_try/` | Everything tried before: tagger v1 to v10, second look, refill, their runs and logs. Read-only, to look up ideas |
| `data/` | The inputs: design images and the vocabulary |

### By step of the assignment

| Step | Second try | Shared, frozen | First try, read-only |
|---|---|---|---|
| 0. Designs (the test inputs) | | `shared/step0_designs/`, images in `data/synthetic/` | |
| Baseline to improve on | | `shared/baseline_v3/`: prompt, schema, run and grades | |
| 1. Generate listings | `second_try/step1_generate/` | | `first_try/step1_generate/` |
| Results | `second_try/runs/` (made by the first run) | | `first_try/runs/`, `first_try/runs_real_designs/` |
| 2. Quality gate | | `shared/step2_gate/` | |
| 3. Human labels | | `shared/step3_human_labels/` | `first_try/labels/` |
| 4. LLM judge | | `shared/step4_judge/`, rules in `shared/rubric.md` | |
| 5. Analysis and scores | `second_try/results_page.py`, `second_try/failure_causes.json` | `shared/step5_analysis/` | |
| 6A. Judge calibration (done) | | `shared/step4_judge/calibration.md` | |
| 6B. Prompt improvement | `second_try/iteration_log.md` | | `first_try/iteration_log.md`, `plan.md` |

The second try uses nothing from `first_try/`, and nothing in `shared/` does either.

## Running the second try

From the repo root. The first two call paid models.

```bash
python -m second_try.step1_generate.run data/synthetic/images_294 --prompt tagger_2_v19 \
  --only 2,3,5,7,10,12,14,16,18,20,21,23,25,28,29,32,34,35,37,39,42,43,45,48,49,51,54,55,57,60   # v3's 30 graded designs
python -m shared.step4_judge.judge second_try/runs/<run_id>
python -m shared.step5_analysis.score second_try/runs/<run_id>
python -m second_try.results_page   # http://localhost:8765/second_try.html; sort the failures in second_try/failure_causes.json first
```

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env   # then add API keys
```
