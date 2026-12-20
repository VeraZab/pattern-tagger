# Iteration log, second try

A separate experiment, in parallel with the first try, starting from the baseline `tagger_a_v3`
(the human's decision, 2026-12-20). The first try's log is
[docs/iteration_log.md](../docs/iteration_log.md).

**What it should verify**: to be set by the human.

**First change from v3**: to be set by the human. Until then `tagger_2_next` is an exact copy of
`tagger_a_v3`.

**Kept apart from the first try.** Everything in this folder is the second try; everything outside
it is the first try, or shared. No first-try file is edited for this one, and nothing in the first
try reads this folder.

| | First try | Second try |
|---|---|---|
| Prompts | `src/pattern_tagger/prompts/` | `second_try/prompts/` (`tagger_2_*`) |
| Code | `src/pattern_tagger/` | `second_try/tagger.py`, `run.py`, `score.py`, `schema.py` |
| Runs | `data/runs/` | `second_try/runs/` |
| New rulings | `data/labels/rulings.json` | `second_try/rulings.json` |
| Log | `docs/iteration_log.md` | `second_try/iteration_log.md` |

Shared and never changed: `src/pattern_tagger/judge.py` with `judge_v5` (it writes grades only into
the run folder it is given), `docs/rubric.md` and the design images. `score.py` here also reads the
first try's rulings, so a complaint already ruled on isn't asked again.

`schema.py` here is the schema v3 ran with. `python -m second_try.schema` checks that it sends the
model exactly what v3 sent and that v3's 60 saved listings pass it unchanged. The first try's
`schema.py` holds lessons learned after v3, which is why it isn't used here.

## Summary

| # | Change | Tagger prompt | Run | Bad tags | Pass all 7 |
|---|---|---|---|---|---|
| 2.0 | Baseline, from the first try | tagger_a_v3 | tagger_a_v3_..._20261215-182232 | 66 of 1,242 | 0 of 30 |

## Entries

### Iteration 2.0: Baseline
- **Date**: 2026-12-20 (the run is from 2026-12-15; nothing new was run or graded)
- **Run**: data/runs/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232, the 30 labeled designs
- **Result, judge** (judge_v5, `score.py`): 0 of 30 pass all 7, failure rate 100%.
- **Result, human** (`data/labels/baseline_human.json`, current labels): 0 of 30 pass all 7. With
  the labels as first given, before the Phase A review, it was 6 of 30.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| Judge | 3 | 30 | 11 | 29 | 22 | 30 | 30 |
| Human | 2 | 30 | 11 | 29 | 22 | 27 | 30 |

Judge, by pattern type (6 designs each). D2, D6 and D7 pass everywhere:

| | All 7 | D1 | D3 | D4 | D5 | Bad tags |
|---|---|---|---|---|---|---|
| Florals | 0 | 0 | 4 | 6 | 2 | 13 |
| Geometric | 0 | 0 | 3 | 6 | 5 | 15 |
| Holiday | 0 | 0 | 2 | 6 | 5 | 13 |
| Kids | 0 | 1 | 2 | 6 | 5 | 13 |
| Textures | 0 | 2 | 0 | 5 | 5 | 12 |
