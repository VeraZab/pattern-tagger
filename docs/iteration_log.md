# Iteration log

One entry per change to the tagger prompt (generator) or the judge prompt, newest
last. Every number comes from a run folder in `data/runs/`, named in the entry.
Commit the code, prompts and this log after each entry ("Iteration N: ...").

Targets (MP1 brief):
- Phase A, judge calibration: human/judge agreement ≥ 80% on every dimension.
  Don't touch the tagger until this holds.
- Phase B, tagger correction: baseline failure rate ≥ 15%, then a drop of more than
  80% (improvement = (baseline - corrected) / baseline ≥ 0.80), and ≥ 80% of
  listings passing all 6 dimensions.
- At least 4 entries.

## Summary

| # | Phase | Change | Tagger prompt | Judge prompt | Run | Lowest agreement | Overall failure rate | Decision |
|---|---|---|---|---|---|---|---|---|
| 1 | Baseline | Version A: no vocabulary | tagger_a_v1 | judge_v1 | | | | |

## Entries

### Iteration 1: Baseline (version A, no vocabulary)
- **Date**:
- **Phase**: Baseline
- **Change**: none, first run. Tagger prompt `tagger_a_v1`, judge prompt `judge_v1`, model `fal/google/gemini-3.8-flash` at temperature 0.7.
- **Run**:
- **Hypothesis**: without a vocabulary the tagger uses vague or misfiled words, so D3 (best words, specific and general mix) and D2 (right classification) fail most, D3 also fails where a general word isn't Spoonflower's term, and taxonomy coverage is low.
- **Result**: per-dimension pass rates, human/judge agreement per dimension, overall failure rate
- **Decision**: establish baseline
- **Next step**:

<!-- Template, copy for each new iteration:

### Iteration N: [brief title]
- **Date**: YYYY-MM-DD
- **Phase**: A (judge) or B (tagger)
- **Change**: what changed from the previous iteration (old prompt version -> new prompt version)
- **Run**: data/runs/<run_id>
- **Hypothesis**: why this should help, tied to the data (worst dimension or worst segment x dimension, with its number)
- **Result**: before -> after numbers (agreement for Phase A; pass rates and failure rate for Phase B)
- **Decision**: keep / revert / modify further
- **Next step**: what to try next based on this result
-->
