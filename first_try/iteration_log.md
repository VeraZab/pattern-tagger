# Iteration log

> Paths here are from before 2026-12-20, when the files were sorted into folders: `data/runs/` is now
> `first_try/runs/` (v3: `shared/baseline_v3/`), `data/labels/` is `shared/step3_human_labels/` or
> `first_try/labels/`, `docs/` is `shared/` or `first_try/`, and `pattern_tagger.<name>` is now in a
> `step` folder. See the [README](../README.md).

One entry per change to the tagger prompt (generator) or the judge prompt, newest
last. Every number comes from a run folder in `data/runs/`, named in the entry.
Commit the code, prompts and this log after each entry ("Iteration N: ...").

Targets (MP1 brief):
- Phase A, judge calibration: human/judge agreement ≥ 80% on every dimension.
  Don't touch the tagger until this holds.
- Phase B, tagger correction: baseline failure rate ≥ 15%, then a drop of more than
  80% (improvement = (baseline - corrected) / baseline ≥ 0.80), and ≥ 80% of
  listings passing all 7 dimensions.
- At least 4 entries.

## Summary

| # | Phase | Change | Tagger prompt | Judge prompt | Run | Lowest agreement | Overall failure rate | Decision |
|---|---|---|---|---|---|---|---|---|
| 1 | Baseline | Version A: no vocabulary | tagger_a_v3 | judge_v1 | tagger_a_v3_..._20261215-182232 | D3 13% | 80% (human) | baseline |
| 2 | A | Judge calibrated on the human's review; rubric v2.3 to v2.5; no made-as | tagger_a_v3 | judge_v2 | tagger_a_v3_..._20261215-182232 | D3 40% | 80% (human) | keep, modify further |
| 3 | A | Rubric v2.6 (title color, title subject, equally close moods); 11 D3 labels changed | tagger_a_v3 | judge_v3 | tagger_a_v3_..._20261215-182232 | D5 63% | 97% (human) | keep, modify further |
| 4 | A | Rubric v2.7 (broad title words, up to two subjects, accent wall); always-bad word list | tagger_a_v3 | judge_v4 | tagger_a_v3_..._20261215-182232 | D5 63% | 100% (human) | keep, modify further |
| 5 | A | Check named flowers and pattern types in titles; near-synonyms fail only in mood | tagger_a_v3 | judge_v5 | tagger_a_v3_..._20261215-182232 | D5 80% | 100% (human) | keep, then the two checks |
| check | A | 16 unseen listings (10 fresh, 6 broken), graded blind | tagger_a_v3 | judge_v5 | phaseA_check | D3 60% blind, 100% reviewed (fresh 10) | 100% (human) | keep judge_v5, freeze rubric |
| 6 | B | Phase A rules in the tagger: never-use words, mood groups, general words, title rules | tagger_a_v4 | judge_v5 | tagger_a_v4_..._20261218-210632 | n/a (judge only) | 77% (judge), from 100% | keep, modify further |
| 7 | B | No nested tags, stricter pattern and technique words; code sends banned and nested tags back | tagger_a_v5 | judge_v5 | tagger_a_v5_..._20261218-211856 | n/a (judge only) | 57% (judge), from 77% | keep, modify further |
| 8 | B | No target number for pattern and technique tags | tagger_a_v6 | judge_v5 | tagger_a_v6_..._20261218-212559 | n/a (judge only) | 70% (judge), from 57% | revert to v5 as the base |
| 9 | B | 3 to 5 pattern and technique tags, with where to look for true ones; human's tag calls | tagger_a_v7 | judge_v5 | tagger_a_v7_..._20261218-214319 | n/a (judge only) | 63% (judge), v5 57% | about level with v5; stop tuning wording alone |
| 10 | B | Second look: the tagger's model checks every tag against the image and removes or replaces it | tagger_a_v7 + reviewer_v1 | judge_v5 | tagger_a_v7_...+reviewer_v1_20261218-215550 | n/a (judge only) | 47% (judge), from 63% | keep, modify further |
| 11 | B | Second look v2: technique is never replaced, short lists can be filled, one-word title fix, code rules for moods and decades | tagger_a_v7 + reviewer_v2 | judge_v5 | tagger_a_v7_...+reviewer_v2_20261218-222404 | n/a (judge only) | 47% (judge), from 47% | keep the technique fix, drop replacements |
| 12 | B | Second look v3: added words only from the human's approved list. Run on the 30 designs not used for tuning | tagger_a_v7 + reviewer_v3 | judge_v5 | tagger_a_v7_...+reviewer_v3_20261219-102206 | n/a (judge only) | 53% (judge), 47% on the tuning designs | keep the list, refill lists under 3 |
| benchmark | B | 25 real designs, compared with the author's gold listings. New step: refill (`fill_v1`), the model is asked once more for a list left under 3 tags. Apostrophes allowed | tagger_a_v8 + reviewer_v4 + fill_v1 | judge_v5 | tagger_a_v8_...+reviewer_v4_20261219-111613 | n/a (judge only) | 44% (judge) | corrected 16 of 25; titles are the weak point |
| benchmark 2 | B | The other 25 real designs; the second look also checks every title word | tagger_a_v8 + reviewer_v5 + fill_v1 | judge_v5 | tagger_a_v8_...+reviewer_v5_20261219-125701 | n/a (judge only) | 56% (judge), 44% on the first 25 | corrected 14 of 25; subject lists and color story are the weak points |
| 13 | B | Back on the 30 designs of iterations 1 to 11, with everything learned since: prominent things must be used, the whole color story, up to 4 obvious missing words | tagger_a_v9 + reviewer_v6 + fill_v2 | judge_v5 | tagger_a_v9_...20261219-201634+reviewer_v6_20261219-202023 | n/a (judge only) | 53% (judge), 57% before the second look, best so far 47% | keep the rules, not better than v7 + reviewer_v2 yet |
| 14 | B | Refill v3: five rules the second look already had. Only the refill ran again | tagger_a_v9 + reviewer_v6 + fill_v3 | judge_v5 | tagger_a_v9_...20261219-201634+reviewer_v6+fill_v3_20261219-203425 | n/a (judge only) | 57% (judge), from 53% | no real difference: 2 listings changed |
| 15 | B | Second look v7: a tag goes only with proof, only obvious words come in, no refill | tagger_a_v9 + reviewer_v7 | judge_v5 | tagger_a_v9_...20261219-201634+reviewer_v7_20261219-214333 | n/a (judge only) | 50% (judge, three-word rule applied; 53% for iteration 13 counted the same way) | the second look does what was asked, the score doesn't move |
| 16 | B | Tagger v10: finds all the right words in the first pass, same number targets. Second look v8: fills short lists to 3 itself, no refill | tagger_a_v10 + reviewer_v8 | judge_v5 | tagger_a_v10_...20261219-223408+reviewer_v8_20261219-224018 | n/a (judge only) | 53% (judge, three-word rule applied) | short lists mostly solved, the score doesn't move |
| 17 | B | Second look v9: every tag is pointed to in the image, and of two close moods one goes. Same v10 listings | tagger_a_v10 + reviewer_v9 | judge_v5 | tagger_a_v10_...20261219-223408+reviewer_v9_20261219-231051 | n/a (judge only) | 40% (judge), from 53% | not shown to be better or worse: the judge changed its verdict on 3 of 8 unchanged listings |

## Entries

### Iteration 1: Baseline (version A, no vocabulary)
- **Date**: 2026-12-15
- **Phase**: Baseline
- **Change**: none, first run. Tagger prompt `tagger_a_v3`, judge prompt `judge_v1`, model `fal/google/gemini-3.8-flash` at temperature 0.7.
- **Run**: data/runs/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232 (60 synthetic designs at 294 px, all ok, $3.55)
- **Hypothesis**: without a vocabulary the tagger uses vague or off words, so D1 (true and useful words) and D3 (specific and general mix) fail most, and taxonomy coverage is low.
- **Result** (human labels, 30 listings, 5 per style; `data/labels/baseline_human.json`): overall failure rate 80% (24 of 30). Fails per dimension: D1 24, D5 4, D3 3, D6 3, D2 0, D4 0, D7 0. Bad tags (D1): 60 of 1,174, median 2 per listing; most are production words (vector, flat, digital illustration) and overused style words (grandmillennial, allover, chintz, japandi, chinoiserie). Gate: 7 of 60 pass, mostly the D1 summary check.
- **Judge** (`judge_v1`, fal/anthropic/claude-sonnet-5.5, temperature 0, $0.95): agreement D1 80%, D2 87%, D3 13%, D4 57%, D5 27%, D6 83%, D7 97%; kappa near 0 on every dimension. The judge fails all 30 overall and is far stricter than the human: it fails near-synonyms (toss, scattered), general-before-specific order and mixed styles, which the human passed. Bad tags: judge 158, human 60, of which the judge named 21. Chart: `agreement_judge_judge_v1_...png` in the run folder.
- **Decision**: establish baseline. Lowest agreement: D3 (13%).
- **Next step**: Phase A, calibrate the judge toward the human on D3, D5 and D4.

### Iteration 2: Judge calibration (judge_v1 -> judge_v2)
- **Date**: 2026-12-17
- **Phase**: A (judge)
- **Change**: `judge_v1` -> `judge_v2`. The human reviewed judge_v1's disagreements (`docs/judge_calibration.md`). Three rules were reworded as rubric amendments, since no tagger version had been compared yet: v2.3 (D2: the style must fit what's drawn), v2.4 (D7: public domain, artists only as "<name> inspired"), v2.5 (D3: a mix of specific and general words, not an order; synonyms fail only in mood). judge_v2 is written from rubric v2.5 plus the review notes, mostly with general examples rather than the reviewed listings, and no longer sees what the design was made as. The human changed 7 labels in review (listed in the calibration notes); overall human failures stay 24 of 30.
- **Run**: data/runs/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232, `judge_judge_v2_fal-anthropic-claude-sonnet-5.5_merged.json` (two parts: the first run lost 24 listings to an empty fal balance and they were regraded with the same prompt and model; $0.93 in all).
- **Hypothesis**: judge_v1 failed listings for things the human accepts (tag order, overlaps outside mood, mixed styles and moods, look words in titles). Writing those decisions into the prompt should lift D3, D4 and D5 most.
- **Result**: agreement, judge_v1 -> judge_v2, both against the current human labels: D1 80% -> 73%, D2 87% -> 100%, D3 20% -> 40%, D4 60% -> 97%, D5 30% -> 67%, D6 83% -> 90%, D7 97% -> 100%. D1 kappa 0.00 -> 0.39. Bad tags: judge 158 -> 60 (human 62); bad tags both named 23 -> 30. The judge now passes 7 listings on D1 that the human failed (too lenient), and still fails D3 on 18 the human passed, mostly for near-synonyms in mood (playful and fun; serene and tranquil). D3 also fails a title color repeated as the broad color (Brown, brown) and a main subject left out of the subject tags when it's in the title; both contradict the rubric. Charts: `agreement_judge_judge_v1_...png` and `agreement_judge_judge_v2_..._merged.png`.
- **Decision**: keep judge_v2; modify further. D2, D4, D6 and D7 meet 80%; D1, D3 and D5 don't.
- **Next step**: human decides on mood near-synonyms (how close counts) and reviews D1 and D5 disagreements; then judge_v3.

### Iteration 3: Judge calibration (judge_v2 -> judge_v3)
- **Date**: 2026-12-17
- **Phase**: A (judge)
- **Change**: `judge_v2` -> `judge_v3`, rubric v2.6. From the review of judge_v2's D3 fails: a subject named in the title counts as covered (the tagger may not repeat it as a tag); a broad color named in the title may repeat as the required broad color tag (rubric v2.6); near-synonyms in mood fail only when a buyer searching one would be just as happy with the other (playful and fun; sweet and cute), while related moods pass (warm and cozy; charming and sweet) (rubric v2.6). The human changed 11 D3 labels to fail (kids/29 for no general subject word; ten for equally close moods; listed in `docs/judge_calibration.md`). Human failures: 24 -> 29 of 30, D3 5 -> 16.
- **Run**: data/runs/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232, `judge_judge_v3_fal-anthropic-claude-sonnet-5.5_20261217-195725.json` ($0.91).
- **Hypothesis**: judge_v2's remaining D3 fails were mostly mood overlaps the human hadn't decided on, plus two misreadings of the title rule. Stating both should bring D3 to 80%.
- **Result**: agreement for all three judges, recomputed against the current human labels so they compare fairly (v1 -> v2 -> v3): D1 80% -> 73% -> 77%, D2 87% -> 100% -> 100%, D3 50% -> 70% -> 80%, D4 60% -> 97% -> 100%, D5 30% -> 67% -> 63%, D6 83% -> 90% -> 90%, D7 97% -> 100% -> 100%. D3 kappa 0.59. Part of D3's rise since iteration 2 comes from the label changes, not the prompt: judge_v1 itself goes from 20% to 50% against the new labels. Bad tags: judge 64, human 62, both named 30. Still short: D1 (77%; the judge passes 5 listings the human failed) and D5 (63%; the judge fails 8 titles the human passed). D6 is 90% but the judge never fails a description (the human fails 3), and D2 and D7 have no fails on either side. Chart: `agreement_phaseA_v1_to_v5.png`.
- **Decision**: keep judge_v3; modify further on D1 and D5.
- **Next step**: human reviews the D1 and D5 disagreements; then the seeded broken listings (D2, D4, D7) and about 10 fresh listings, both labeled without seeing the judge.

### Iteration 4: Judge calibration (judge_v3 -> judge_v4)
- **Date**: 2026-12-18
- **Phase**: A (judge)
- **Change**: `judge_v3` -> `judge_v4`, rubric v2.7. D5: a broad word is fine in the title when it's the best one for its category; a title names one or two main subjects, else the theme. D1 and D5: accent wall only on a statement design. D1: the always-bad word list grew (illustration, allover, period drama, pen sketch, crisscross, frock). The human's labels changed to match (allover marked on 12 more listings, accent wall on 4, and others; see `docs/judge_calibration.md`). Human failures: 29 -> 30 of 30, D1 24 -> 28.
- **Run**: data/runs/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232, `judge_judge_v4_fal-anthropic-claude-sonnet-5.5_20261218-194009.json` ($0.97).
- **Hypothesis**: judge_v3 missed D1 fails because it didn't know which words the human never accepts, and failed titles for broad words the human accepts. Stating both should lift D1 and D5 to 80%.
- **Result**: agreement against the current labels (v1 -> v2 -> v3 -> v4): D1 93% -> 67% -> 77% -> 97%, D2 87% -> 100% -> 100% -> 97%, D3 50% -> 70% -> 80% -> 77%, D4 60% -> 97% -> 100% -> 97%, D5 30% -> 67% -> 63% -> 63%, D6 83% -> 90% -> 90% -> 90%, D7 97% -> 100% -> 100% -> 100%. D1 worked: kappa 0.78, and the judge names 52 of the human's 79 bad tags (73 named in all). But the bad words in the prompt come from these same 30 listings, so D1 may be lower on fresh ones. D5 didn't move: the judge fails 8 titles the human passed and passes 3 the human failed. D3 slipped by one listing. The judge still never fails a description (the human fails 3). Chart: `agreement_phaseA_v1_to_v5.png`.
- **Decision**: keep judge_v4; modify further on D5 and D3.
- **Next step**: the human reviews the 8 titles the judge fails; then at most one more judge version before the seeded and fresh checks.

### Iteration 5: Judge calibration (judge_v4 -> judge_v5)
- **Date**: 2026-12-18
- **Phase**: A (judge)
- **Change**: `judge_v4` -> `judge_v5`, same rubric (v2.7). D5: the judge checks every flower, animal and pattern type named in a title against the image, and accepts true background, style and mood words and two names for one subject. D3: near-synonyms fail only in mood, and every pair of mood tags is checked. The human reviewed the 13 open D3 and D5 calls and changed 6 labels (D3: kids/25, holiday/37, florals/12; D5: florals/12, holiday/43, geometric/18).
- **Run**: data/runs/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232, `judge_judge_v5_fal-anthropic-claude-sonnet-5.5_20261218-195942.json` ($0.94).
- **Hypothesis**: judge_v4's D5 misses came from failing title words the human accepts and trusting wrong flower and pattern names; its D3 misses from applying the mood rule to other categories. Stating both should bring D3 and D5 to 80%.
- **Result**: agreement against the current labels (v1 -> v4 -> v5): D1 93% -> 97% -> 97%, D2 87% -> 97% -> 100%, D3 60% -> 87% -> 87%, D4 60% -> 97% -> 100%, D5 40% -> 73% -> 80%, D6 83% -> 90% -> 90%, D7 97% -> 100% -> 100%. Every dimension is at 80% or more for the first time. Much of the rise on D3 and D5 comes from the label changes: judge_v4 itself rises from 77% to 87% on D3 and from 63% to 73% on D5 against the new labels. Bad tags: judge 75, human 78, both named 52. Weak spots: D5 is exactly at the target (24 of 30); the judge still never fails a description (the human fails 3); D2 and D7 have no human fails, so their 100% says little. Chart: `agreement_phaseA_v1_to_v5.png`.
- **Decision**: keep judge_v5 and stop tuning on these 30.
- **Next step**: the two checks, 16 listings the human grades without seeing the judge: 10 fresh ones picked at random and 6 broken on purpose (D2, D4, D7).

### Phase A check: 10 fresh and 6 broken listings (judge_v5, no prompt change)
- **Date**: 2026-12-18
- **Setup**: 16 listings never used for calibration, from the same run. 10 fresh ones, two per pattern type, picked at random; 6 broken on purpose, two each for D2, D4 and D7. The human graded all 16 in mixed order without seeing the judge or which were broken. Files: `data/runs/phaseA_check/` (with `key.json`), `data/labels/check_human.json` (blind), `data/labels/check_human_reviewed.json` (after review). Judge cost $0.52.
- **Broken listings**: the judge caught 6 of 6 on the dimension that was broken. The human caught 3 of 6 grading blind, and confirmed the other 3 as misses.
- **Agreement, blind (the official score)**: fresh 10: D3 60%, D5 80%, every other dimension 100%. All 16: D1 100%, D2 94%, D3 56%, D4 81%, D5 75%, D6 100%, D7 100%.
- **Agreement after review**: fresh 10: 100% on every dimension. All 16: D5 88%, the rest 100%. The human reviewed all 15 differences: 13 were misses, 2 were judge mistakes (both D5: c04, c09). This is weaker evidence than the blind score, since the human had read the judge's reasons by then.
- **Reading**: D3 misses the 80% target on the blind grades. The cause looks like the blind grading rather than the judge: D3 means checking every pair of mood tags and looking for a general word, and the human passed all 16 blind, as on the first 30 (4 fails at first, 19 after review).
- **Weak spots**: D1 agrees on every listing, but all 16 fail it, and the judge named only about half of the human's bad words. D6 has no fails on either side, so it's still untested.
- **Decision**: keep judge_v5 unchanged and freeze the rubric at v2.7. Phase A ends here, with D3's blind score as a known limit.
- **Next step**: Phase B, a new tagger prompt with the rules from Phase A.

### Iteration 6: Tagger correction (tagger_a_v3 -> tagger_a_v4)
- **Date**: 2026-12-18
- **Phase**: B (tagger)
- **Change**: `tagger_a_v3` -> `tagger_a_v4`, with the schema descriptions changed to match. New: a list of words never to use (allover, vector, digital illustration, flat, hard edge...), one mood per group of near-identical moods, at least one general word per category, the v2.7 title rules, accent wall only on statement designs, leave out unsure tags, everyday words in the description. Model and temperature unchanged.
- **Run**: data/runs/tagger_a_v4_fal-google-gemini-3.8-flash_20261218-210632, the same 30 designs as the baseline labels (tagger $2.45, judge $1.10).
- **Hypothesis**: most baseline fails are a short list of words and equally close moods, so naming them in the prompt should remove most D1 and D3 fails.
- **Result** (judge_v5 on both versions, same 30 designs): listings passing all 7 went from 0 to 7 of 30, so the failure rate went from 100% to 77%. Passes per dimension, v3 -> v4: D1 3 -> 16, D2 30 -> 29, D3 11 -> 23, D4 29 -> 30, D5 22 -> 27, D6 30 -> 29, D7 30 -> 30. Bad tags 75 of 1,242 -> 23 of 1,256, median 2.5 -> 0. 20 of the 23 failing listings fail on a single dimension.
- **What still fails**: ditsy on designs that aren't small scale (4 listings; the prompt itself offered ditsy as a replacement for allover); a tag inside another tag (floral with dark floral, geometric with geometric shapes; 6 of the 7 D3 fails); empty general words (shapes, sewing); technique words that aren't visible (linocut, stamped). Some fails look like judge mistakes the human already ruled on: Damask in the title of florals/3, and allover in textures/54's summary, which isn't a tag.
- **Caveat**: one run at temperature 0.7, graded only by the judge, on the designs the rules were learned from. The other 30 designs are kept for a later check.
- **Decision**: keep, modify further.
- **Next step**: tagger_a_v5 for the four patterns above.

### Iteration 7: Tagger correction (tagger_a_v4 -> tagger_a_v5)
- **Date**: 2026-12-18
- **Phase**: B (tagger)
- **Change**: `tagger_a_v4` -> `tagger_a_v5`: no tag inside another tag, ditsy only for tiny motifs, specific pattern types and print processes only when visible, count the main subjects before titling. Also a code check in `schema.py`: a listing with a banned word or a nested tag is sent back to the model. The banned list holds only words the human failed or ruled out (sewing and shapes were left out: the human passed them).
- **Run**: data/runs/tagger_a_v5_fal-google-gemini-3.8-flash_20261218-211856, the same 30 designs (tagger $2.37, judge $1.01).
- **Hypothesis**: nested tags and ditsy cause most of v4's repeat fails, so removing them should fix D3 and part of D1.
- **Result** (judge_v5, v3 -> v4 -> v5): listings passing all 7: 0 -> 7 -> 13 of 30; failure rate 100% -> 77% -> 57%. D3 11 -> 23 -> 28. D1 3 -> 16 -> 14, with bad tags 75 -> 23 -> 33, so D1 didn't improve and is now the main blocker (16 of the 17 failing listings). D2 30 -> 29 -> 28, D4 29 -> 30 -> 30, D5 22 -> 27 -> 26, D6 30 -> 29 -> 29, D7 30 throughout.
- **What still fails**: one to four stray tags in a long list, mostly pattern and technique words added to reach about 5 (trellis, lattice, stamped, carved, dimensional, serigraph). Some are words the human has passed before (shapes, sewing, trompe loeil), where the judge is stricter than the human.
- **Human tag check** (2026-12-18): of the 33 tags the judge called bad, the human agreed on 22 (67%). 15 of the 16 listings that failed D1 still have at least one bad tag, so the score stays at 13 of 30. The human saw that the judge had flagged these tags, and unflagged tags weren't checked.
- **Caveat**: one run at temperature 0.7, graded by the judge; changes of a few listings, such as D1 16 -> 14, can be chance.
- **Decision**: keep, modify further.
- **Next step**: stop asking for about 5 pattern and technique tags; ask only for the ones that are clearly visible.

### Iteration 8: Tagger correction (tagger_a_v5 -> tagger_a_v6)
- **Date**: 2026-12-18
- **Phase**: B (tagger)
- **Change**: `tagger_a_v5` -> `tagger_a_v6`: pattern and technique have no target number, only words that can be pointed to in the image, even if just 2; a final check of every tag against the image; whimsical never on a formal, traditional design; title color after every other word.
- **Run**: data/runs/tagger_a_v6_fal-google-gemini-3.8-flash_20261218-212559, the same 30 designs (tagger $2.42, judge $1.05).
- **Hypothesis**: the target of about 5 makes the tagger add untrue pattern and technique words, so dropping it should fix D1. Known risk: D3 fails a category that stops short.
- **Result** (judge_v5, v5 -> v6): listings passing all 7: 13 -> 9 of 30; failure rate 57% -> 70%. D1 improved, 14 -> 18, with bad tags 33 -> 13. D3 fell from 28 to 17, mostly because pattern and technique now stop too short (pattern 4.2 -> 2.4 tags per listing, technique 3.5 -> 2.0). D5 26 -> 24, D2 28 -> 30, D6 29 -> 30, D4 and D7 30.
- **Reading**: the hypothesis held for D1, but the change went too far: fewer tags cost more on D3 than they gained on D1.
- **Known judge differences**: textures/60 fails D3 only for repeating faux plaster from its title, which the human allows on a texture design; sewing is the only D1 fail on two listings, and the human has passed it; Damask on florals/3.
- **Decision**: revert: the next version starts from tagger_a_v5.
- **Next step**: a middle setting for pattern and technique (about 3 to 5, all clearly visible), with the human's whimsical rule.

### Iteration 9: Tagger correction (tagger_a_v5 -> tagger_a_v7)
- **Date**: 2026-12-18
- **Phase**: B (tagger)
- **Change**: from `tagger_a_v5`: 3 to 5 pattern and technique tags, with a list of places to look for true ones (kind, type, layout; medium, marks); the human's calls from the v5 tag check (shapes, repeating, continuous never; moody, rustic, nature only where they fit; whimsical allowed on charming traditional designs); title color after every other word; a final check of each tag.
- **Run**: data/runs/tagger_a_v7_fal-google-gemini-3.8-flash_20261218-214319, the same 30 designs (tagger $2.69, judge $1.01).
- **Hypothesis**: telling the tagger where to look for true words fixes D1 without making lists too short for D3.
- **Result** (judge_v5, v5 -> v7): listings passing all 7: 13 -> 11 of 30; failure rate 57% -> 63%. D5 26 -> 30 and D2 28 -> 30. D1 14 -> 13, bad tags 33 -> 32. D3 28 -> 25, D4 and D7 30, D6 29.
- **Reading**: the hypothesis failed. The suggested technique words were copied onto designs they don't fit: line art is called bad on 5 listings, ink on 3. More broadly, D1 has stayed between 13 and 18 since v4. About 1 tag per listing is wrong out of 39, and one is enough to fail. Which listings pass is partly chance: 22 of the 30 have passed in at least one of v4 to v7, but only 6 passed in both v5 and v7.
- **Known judge differences**: sewing is the only fail on textures/54, and the human passes it; the judge counted the Spoonflower style modern as a repeated title word on geometric/20, which the rubric exempts.
- **Decision**: keep v7's title and style rules, drop its list of suggested technique words, and stop changing only the wording.
- **Next step**: a second step that looks at the image again and removes tags that don't fit.

### Iteration 10: Second look (tagger_a_v7 -> tagger_a_v7 + reviewer_v1)
- **Date**: 2026-12-18
- **Phase**: B (tagger)
- **Change**: a new step, `review.py` with `reviewer_v1`, on the same listings as iteration 9. The tagger's model at temperature 0 looks at the image again, gives evidence for every tag, and keeps, removes or replaces it. Code refuses a change that breaks a listing rule. Title, audience, Spoonflower styles and description are untouched.
- **Run**: data/runs/tagger_a_v7_fal-google-gemini-3.8-flash_20261218-214319+reviewer_v1_20261218-215550, the same 30 designs (review $1.30, judge $1.07).
- **Hypothesis**: spotting a wrong tag is easier than never writing one, so a second look should fix D1, which prompt wording hadn't moved since v4.
- **Result** (judge_v5, v7 -> v7 + review): listings passing all 7: 11 -> 16 of 30, the best so far; failure rate 63% -> 47%. D1 13 -> 21, bad tags 32 -> 11 of 1,156. D3 stays at 25. D5 30 -> 28 although no title changed, so that is the judge varying. D2, D4 and D7 30, D6 29.
- **What it changed**: 64 tags: 26 removed and 38 replaced. It caught 23 of the 32 tags the judge had called bad. It also changed 41 the judge had passed.
- **What still fails**: its own replacements. 7 of the 38 were judged bad, 6 of them in technique (flat color twice, digital render, drawing, engraving, shibori), and they are the only D1 problem on 6 of the 9 listings that fail D1.
- **Known judge differences**: on florals/7 the judge asks for Chintz in the title, which the human ruled wrong for that design; on geometric/20 it counts the Spoonflower style modern as a repeated title word, which the rubric exempts.
- **Caveat**: one run, graded only by the judge, on the designs the rules were learned from.
- **Decision**: keep the second look, modify further.
- **Human check of the fails** (after the run): the human went through the 14 failing listings and agreed with 15 of the judge's 19 fails. Three listings have no real mistake left (florals/3, holiday/42, holiday/48). Official score: 16 of 30 (judge). With the human's corrections: 19 of 30. Only the fails were checked, not the 16 passes, so the corrected score can only go up and is reported separately.
- **Next step**: `reviewer_v2`, written but not run. Wrong technique tags are removed, not replaced; short pattern and technique lists can get one or two plain, true words (technique from a fixed list); a title with no subject or pattern word can change by one word; code removes a second equally close mood, a decade already in the title, and never-searched words (flat color, digital render, drawing added).

### Iteration 11: Second look v2 (reviewer_v1 -> reviewer_v2)
- **Date**: 2026-12-18
- **Phase**: B (tagger)
- **Change**: `reviewer_v2` and code in `review.py`, from the human's check of iteration 10's fails. Wrong technique tags are removed, never replaced; a pattern or technique list under 4 can get one or two plain words (technique from a fixed list); a title with no subject or pattern word may change by one word; code removes a second equally close mood, a decade the title already names (every decade, 1900s to 2020s), and never-searched words.
- **Run**: data/runs/tagger_a_v7_fal-google-gemini-3.8-flash_20261218-214319+reviewer_v2_20261218-222404, the same iteration 9 listings (review $1.12, judge $1.02).
- **Hypothesis**: bad technique replacements were the main D1 problem left, so D1 should rise without D3 falling.
- **Result** (judge_v5, v1 -> v2): listings passing all 7: 16 -> 16 of 30. D1 21 -> 24, bad tags 11 -> 6 of 1,135. D3 25 -> 23. D5 28 -> 29, D6 29 -> 30. D2, D4 and D7 30. Seven listings started passing and seven stopped.
- **What worked**: no technique word the review left in or added on purpose was judged bad except one the tagger wrote (textured, kids/25); none of the 14 added tags was judged bad.
- **What went wrong**: five of the seven lost listings were lost to the review itself: a bad replacement on geometric/16 (chinoiserie) and kids/32 (illustrative), and pattern or subject lists left short on florals/2, geometric/23 and holiday/45. Three of the 22 replacements were judged bad, half of all bad tags left. Moving Floral or Geometric into the title took the tag out of a list that was already short. The other two (geometric/18 title, kids/25 textured) had not changed, so that is the judge varying.
- **Found later (2026-12-19)**: the review wrote notes such as "replaces chintz (none)" into the tag rationale, which the judge reads. In 4 D1 fails of iterations 10 and 11 (drawing, shibori, damask, chinoiserie) the judge quoted the note as a sign of a filler word. It gave other reasons too, so the scores stay as they are. Fixed in `reviewer_v3`: a swap needs its own evidence from the image, and only that goes into the rationale.
- **Corrected score**: 20 of 30. Four fails go against rulings already made: damask on florals/3 and daffodil on holiday/42 (human, iteration 10), faux repeated on textures/60 (human), and the Spoonflower style modern on geometric/20 (exempt in the rubric). The passes were not re-checked. Official score: 16 of 30.
- **Decision**: stop tuning on these 30 designs; the score moves by about as much as the judge and the review vary between runs.
- **Next step**: `reviewer_v3`, written 2026-12-19 and not run. Every word the second look puts in must be on the approved list (`final_vocabulary.csv`, same category, not skipped), the human's idea. The list has no subjects, so those stay free. Swaps are allowed, also in technique, where 3 tags are enough and the words most often wrong so far (line art, ink, crosshatch and others, `RISKY_TECHNIQUES`) are never put in. A title change goes through with the tag list refilled. Code refuses an added word that repeats the title or another tag, also as a plural or in other words (scandi and scandinavian, `SAME_THING`). When two tags contradict each other (directional and toss, muted and bold), the one the image clearly shows stays. The list itself was rebuilt the same day: Spoonflower's words plus the human's own working vocabulary, approved word by word (845 active words, was 499; five of them were suggested in the judge's reasons). Why: across the judged runs of tagger v4 to v7, tags on the old list were called bad in 35 of 3,712 cases (0.9%), others in 83 of 3,299 (2.5%). Replaying the saved answers of v1 and v2, the only bad word still let in is damask on florals/3, which the human accepts. The tagger itself still doesn't see the list (version B). Then a test on the other 30 designs. 16 of those were in the Phase A check, where the human's answers shaped some rules, so the 14 never used (4, 9, 11, 13, 15, 19, 26, 27, 33, 40, 46, 47, 50, 53) are reported separately.

### Iteration 12: Test on the other 30 designs (tagger_a_v7 + reviewer_v3)
- **Date**: 2026-12-19
- **Phase**: B (tagger)
- **Change**: `reviewer_v3` (see iteration 11, next step), and new designs: the 30 synthetic ones no tagger prompt was tuned on. 14 of them had never been used for anything; 16 were in the Phase A check of the judge.
- **Run**: data/runs/tagger_a_v7_fal-google-gemini-3.8-flash_20261219-101136+reviewer_v3_20261219-102206 (tagger $2.62, review $1.90, judge $1.08). textures/50 and textures/52 were tagged in a second run, 20261219-102110, because the fal balance ran out; same prompt and model.
- **Hypothesis**: the score holds on designs the rules were not learned from.
- **Result** (judge_v5): 14 of 30 pass all 7, against 16 of 30 on the tuning designs with v1 and v2. Never used: 8 of 14. Phase A check designs: 6 of 16. D1 24, D2 30, D3 21, D4 30, D5 26, D6 29, D7 30. Bad tags 14 of 1,201.
- **What went wrong**: D3 fails 9 listings. Four are textured solids (textures/50, 52, 56, 59) failed for repeating the faux texture of the title, three of them also for solid next to textured solid; the rubric and the judge prompt both allow a textured solid to repeat those. Five have lists judged too short. In D1, 7 of the 14 bad tags were put in by the second look (of 56 added): graphic 3 of 10, stylized 2 of 7, symmetrical, textured. Graphic was never judged bad in the earlier rounds (10 uses).
- **Not comparable directly**: the second look and the designs changed at the same time, so this does not show whether v3 is better or worse than v2.
- **Human's check of the 16 fails** (data/labels/tagger_a_v7_review_v3_fails_human.json): of 28 judge complaints the human agreed with 13 and overruled 15. Overruled: the faux repeat on textured solids, polka dot on open rings, stylized, symmetrical on a stripe, kitsch, anime and comic on a kawaii design, and graphic on a Memphis design, and two lists called too short. Confirmed: lists left too short (florals/4, kids/33, kids/36, textures/52), and graphic on a traditional ticking stripe.
- **Corrected score**: 21 of 30, after the human cleared up three answers whose note and button disagreed (geometric/17 passes; geometric/24 and textures/52 stay fails). Passes were not re-checked. Official score: 14 of 30.
- **Seen by the human**: the judge suggests words the human left off the approved list (medallion, dry brush, colored pencil), because it doesn't see the list. The judge is frozen, so this stays and is a known source of wrong D3 fails.
- **Why lists got short**: the second look removed up to three technique words and offered one or none back, although told to bring the list up to 3; nothing in code enforced it. 7 of 30 listings ended with a list under 3.
- **Decision**: keep the approved list, fix the short lists, stop scoring on these 30 as unseen designs: their fails have now been read.
- **Next step**: `tagger_a_v8` (v7, but a title may keep an apostrophe inside a word: St Patrick's Day), `reviewer_v4` and `fill_v1`, written 2026-12-19 and not run. A list that ends under 3 tags goes back to the model once, with that category's approved words, and code adds the first ones that pass every check. If nothing true is left the list stays short. Graphic only on modern-looking designs. `cottage garden` added to the list (846 active words).

### Benchmark: 25 real designs (tagger_a_v8 + reviewer_v4 + fill_v1)
- **Date**: 2026-12-19
- **Phase**: B (tagger)
- **Run**: data/runs/tagger_a_v8_fal-google-gemini-3.8-flash_20261219-111126+reviewer_v4_20261219-111613 (tagger $2.27, review $1.67, judge $0.85). The author finished all 25 gold listings before seeing any result.
- **Result, judge_v5**: 14 of 25 pass all 7 (56%; 47% on the 30 synthetic designs of iteration 12). D1 20, D2 25, D3 22, D4 25, D5 18, D6 25, D7 25. Bad tags 8 of 977. Titles are now the weakest point.
- **Result, gold**: the listing (title and tags) holds 156 of 306 gold tags (51%) and 231 of 442 gold words (52%).
- **Read with care**: the tagger writes 39 tags per listing, and more tags find more gold words. Its tags without the title find 40%. The author's old shop tags were on the gold page as a help while the gold was written.
- **Corrected after the first look**: `gold.py` first left out the tagger's Spoonflower styles, so minimal or modern counted as missed although the listing had them (48% of gold tags then). The plan counts a word found anywhere in the listing.
- **Refill**: 6 of 25 listings had a list under 3 and all were refilled; 2 of the 10 words added were judged bad (dreamscape, color block on a plain solid).
- **Human's check of the 11 fails**: agreed with 14 of 18 complaints. Overruled: "and" as a filler word in Arts and Crafts, dreamscape, a title with no subject on a design with more than two (kids/real-03: Pastoral names the theme), and once more the faux repeat on a textured solid (the rubric and the judge prompt allow it, the judge fails it anyway).
- **Corrected score**: 16 of 25 (64%). Passes were not re-checked. Official score: 14 of 25.
- **What went wrong**: 5 of the 9 real fails are titles, and the second look changed none of them, because it only acts when a title names no subject, theme or pattern. One title left out the right word although the tags had it (marbled); three had a word that is untrue or not searched (Global Resort, Wiggle Ribbon, Art Deco); one had shade names too dark for the image.
- **Changed for free**: a filler word inside a fixed term passes the code check, and a plain solid's pattern list is no longer refilled.
- **Next step**: `reviewer_v5`, written 2026-12-19 and not run: the second look also gives evidence and a verdict for every title word, and corrects the title. Code lets only words found wrong go out and at most 3 known words come in, a color only at the end, and only shade names change on a solid; when the correction breaks a rule, the wrong words are just dropped. Its rules come from these 25 designs, so the test is the other 25 real designs, which nothing has run on (no gold; judge only).

### Benchmark: the other 25 real designs (tagger_a_v8 + reviewer_v5 + fill_v1)
- **Date**: 2026-12-19
- **Phase**: B (tagger)
- **Change**: the second look's title check (`reviewer_v5`), on 25 real designs nothing had run on before (5 per type, no gold).
- **Run**: data/runs/tagger_a_v8_fal-google-gemini-3.8-flash_20261219-125310+reviewer_v5_20261219-125701 (tagger $2.37, review $1.46, judge $0.86). Two listings (geometric/real-33, florals/real-34) hit a rate limit in the judge and were graded right after in a second file, same judge and settings.
- **Hypothesis**: titles were the weakest point, so D5 and the total should rise; the goal was 20 of 25.
- **Result, judge_v5**: 11 of 25 pass all 7 (44%), against 14 of 25 on the first real designs. D1 19, D2 25, D3 16, D4 25, D5 21, D6 24, D7 25. Florals 5 of 5, geometric 3, textures 2, kids 1, holiday 0.
- **Titles**: D5 18 -> 21 of 25. The title check changed 9 titles; 7 of those pass D5. One new title was failed for a word the check put in ("and" in Stars and Stripes, which the code check on new titles doesn't look for).
- **What went wrong**: D3 22 -> 16. Eight of the 9 D3 fails name the subject list (too short, or too general). The refill skips subject on purpose, since the approved list has no subjects, and the second look shortened that list: 11 listings had under 5 subject tags before it, 15 after. A subject word that moves into the title also leaves the tags.
- **Not comparable directly**: the designs and the second look changed at the same time, and 3 listings is within what the score moves between runs.
- **Human's check of the 14 fails**: agreed with 15 of 24 complaints, among them all 9 D3 fails. Overruled: tessellation, marks, characters, markings, slubby, coordinate, a broad color in the title on two designs (green, yellow), and one description.
- **Corrected score**: 14 of 25 (56%). Passes were not re-checked. Official score: 11 of 25.
- **Missed by the judge, seen by the human**: kids/real-23, red, yellow and blue snakes on black, was listed as moody and gothic for interiors. The color story is a main element in deciding audience and mood, and bright motifs stay playful on a black background. The tagger's prompt caused it ("moody only on dark or deep colors").
- **Human's notes on all 25 listings** (2026-12-19, after the fails were ruled on): the obvious words get lost. Missed: windowpane or grid on a houndstooth, neon on glowing roses (listed as pastel), Cyrillic on an alphabet. Specific words taken only to have specific words: elderflower for blossoms. Words from another world than the design: fish scale and clamshell on rainbows, Greek key and fretwork on loose brush marks, woodland on wood grain. Uses should follow from what the other words have in common (neon summer roses: swimwear, activewear). American words, not British ones (puppytooth, smart). Never again: directional, half drop, xmas, footwear, stems.
- **"And" inside a term** (the human's rule, 2026-12-19): the "and" in Arts and Crafts or Stars and Stripes isn't filler. `judge_v5` fails it (florals/real-30, kids/real-08) and stays frozen, so that every version is graded the same way. The tagger prompt and the code check allow it; a fail for it is overruled in the corrected score, never in the official one.
- **Next step** (2026-12-19, not run; a prompt gets its version number only when it runs): the setup of this run plus what the human noticed in it. `tagger_a_v9` is `tagger_a_v8` with: one opening flow (summary, the obvious things first; audience, from the subject and the whole color story; pick the most prominent things, which must all be in the title or a tag; fill in the rest), color by first impression (neon, not pastel), plain fitting words never dropped for specific ones, familiar flower names, names that fit the whole design, uses last and from the other words, American words, 7 more never-used words, an "and" a term needs, and no tags that contradict each other, say the same thing or repeat a decade from the title. `reviewer_v6` is `reviewer_v5` with the same rules, up to 4 obvious missing words, and more subject words until there are 5. `fill_v2` is `fill_v1` with the color story and the number of words needed; technique on a textured solid is filled up to 5. The rubric and `judge_v5` stay frozen.
- **Both prompts checked against each other** (2026-12-19): crosshatch is no longer an example texture for the tagger, since the second look removes it on woven textures; titles may keep a normal hyphen in both (Hand-Drawn). The second look and the refill now also get the audience, so the uses they add suit it, and know the accent wall rule. The second look also got the tagger's hand-drawn rule and leaves the empty lists of a plain solid empty; the refill got the woodland and neon rules.
- **Vector, flat and monoline allowed** (the human's rule, 2026-12-19): no longer on the never-use list of the next prompts and the code check. Vector and flat go on crisp, evenly colored shapes only, monoline on lines of one even thickness. All three are on the approved word list too, so the second look can add them. The frozen `judge_v5` was written when they were banned, so it can still fail them: that counts in the official score and is overruled in the corrected one.
- **For the version after this one**: `fill_v3` (iteration 14) is `fill_v2` plus five rules the second look already had: no word that says the same as the title, a faux material needs that look, pattern names need their own structure, a style needs its own features, no contradicting tags. Found while `fill_v2` was running: it added freehand to a title with Hand-Drawn.
- **Why the summary changed**: on this run's summaries, neon was seen but not used in the listing, Cyrillic was misread as Latin, and the grid on a houndstooth was never seen.
- **Known tension with the frozen rubric**: D3 wants most words in a category to be specific. The tagger now keeps every plain word that clearly fits and adds specific ones on top, so a list with many plain words may still fail D3.
- **Read the rerun with care**: several things change at once and the rules come from these same 25 designs.
- **No unseen designs are left**: all 50 real and 60 synthetic ones have been used, so a rerun shows whether these fixes work, not how the tagger does on new designs.

<!-- Template, copy for each new iteration:

### Iteration 13: Everything learned so far, back on the first 30 designs (tagger_a_v9 + reviewer_v6 + fill_v2)
- **Date**: 2026-12-19
- **Phase**: B (tagger)
- **Change**: see the next step of the entry above. Many changes at once, on purpose: the human wanted all learnings together, on the designs that have the baseline.
- **Run**: data/runs/tagger_a_v9_fal-google-gemini-3.8-flash_20261219-201634 and its second look +reviewer_v6_20261219-202023 (tagger $2.63, second look $2.50, judge $1.03 and $1.02). 11 second looks and 3 gradings were refused with error 429 and done again with the same prompts.
- **Result** (judge_v5): tagger_a_v9 alone 13 of 30 (v5 13, v7 11). After the second look 14 of 30, against 16 for tagger_a_v7 with reviewer_v1 or v2. Final, against v7 + reviewer_v2: D1 24 -> 19, D2 30 -> 29, D3 23 -> 23, D4 30, D5 29 -> 29, D6 30 -> 28, D7 30. Bad tags 6 -> 20.
- **What still fails**: 12 of the 20 bad tags are vector, flat and monoline, which the human allowed for this version and the frozen judge doesn't: vector failed 6 of 6 times, flat 5 of 6, monoline 1 of 2. geometric/16 and holiday/37 failed only because of them. 4 bad tags were put in by the second look (ogee, climbing, flat, stylized). D3 fails 7 listings: short lists, close moods, a title word repeated in another form.
- **Vector, flat and monoline stay allowed** (the human's decision after seeing this result, 2026-12-19): the judge fails vector and flat because the human failed them in the baseline labels, on these same designs, and changed the rule later. `judge_v5` stays frozen. Since the same day `score.py` takes these three words out of D1's bad tags in every version, and that is the official score. v3 to v8 don't change (the baseline stays 0 of 30; v4 to v8 hardly used the words). In this entry and the next: v9 alone 13 -> 15, with the second look 14 -> 16, with fill_v3 13 -> 15. The numbers above and in the summary table are from before the rule. The code can't tell when one of the words is untrue of a design; spot-checks have to. With only these three words overruled: 16 of 30 (D1 19 -> 24; geometric/16 and holiday/37 now pass), v9 alone 15, with fill_v3 15.
- **Caveat**: one run at temperature 0.7; a few listings of difference can be chance.
- **Human's check of the 16 fails**: agreed with 17 of 31 complaints (4 of them "close"). Overruled: the 12 vector, flat and monoline tags, minimalist on kids/34, and the repeated faux plaster on the textured solid textures/60, a repeat the human had already allowed.
- **Corrected score**: 17 of 30 (D1 24, D2 29, D3 24, D4 30, D5 29, D6 28, D7 30), against 20 for tagger_a_v7 + reviewer_v2. Official score: 16 (14 before the rule for the three words).
- **Missed by the judge, seen by the human**: holiday/48, a red and green tartan, has no christmas tag. tagger_a_v7 had it.
- **What is left**: 13 fails. 5 fail only D3: a list too short (geometric/18, holiday/48, textures/57), two close moods (geometric/21), a title word in another form (geometric/14, scallop and scalloped). Three wrong tags were put in by the second look (ogee, climbing, stylized).
- **What the second look does to a listing** (counted on the saved runs): it took 85 tags out of this run's listings, and the judge had failed only 9 of them; most removals had "none" as evidence, so the model removed what it couldn't quickly justify. It fixed 5 listings and broke 4, some by leaving lists short. Since the approved list exists (`reviewer_v3`), the judge failed 13 of the 203 words it put in to fill a gap (8 of 107 replacements, 5 of 96 additions to short lists) and 0 of the 33 it put in because they were obvious and missing.
- **Dropped, never run**: filling every list under 4 tags (it would add more gap fillers), and catching energetic with dynamic or scalloped with Scallop by code (the human's point: a list of words never catches them all).
- **Next step** (`reviewer_v7`, not run), the human's choice of two changes: (1) the second look adds only obvious words, at most 4, each with the place in the image where it shows, and only subjects, themes, patterns and colors; no replacements, no filling up, so the refill is off for this run; (2) a tag goes only with proof that it is wrong, and code keeps it when no proof is given. The title check stays the same. It reads the saved tagger_a_v9 listings. Not included: telling the second look to take out close moods and repeated title words that are already there, which no version does yet.

### Iteration 14: Refill v3 (fill_v2 -> fill_v3)
- **Date**: 2026-12-19
- **Phase**: B (tagger)
- **Change**: `fill_v3`: no word that says the same as the title in other words, faux materials, pattern names and styles need their own look, no contradicting tags. New `refill.py` replays the saved second look and runs only the refill.
- **Run**: data/runs/tagger_a_v9_..._20261219-201634+reviewer_v6+fill_v3_20261219-203425 (refill $0.08, judge $0.07). 4 listings needed a refill, 2 came out different and were graded again; the other 28 kept their grades.
- **Result** (judge_v5): 14 -> 13 of 30. kids/25 passes as before (japandi -> folk art). holiday/45 got color block instead of freehand, as intended, and now fails D3 for short subject and technique lists, which were just as short before: the judge varied, not the listing.
- **Decision**: keep fill_v3's rules; too few listings to measure them.

### Iteration 15: A second look that needs proof (reviewer_v6 -> reviewer_v7)
- **Date**: 2026-12-19
- **Phase**: B (tagger)
- **Change**: the human's two changes: a tag is removed only with proof from the image (code keeps it when none is given), and only obvious words come in, at most 4, each with the place where it shows. No replacements and no refill. The prompt went from 2,099 to 1,413 words. Title check unchanged.
- **Run**: data/runs/tagger_a_v9_..._20261219-201634+reviewer_v7_20261219-214333, on the saved tagger_a_v9 listings (second look $1.07). 10 listings came out unchanged and kept their grades; 20 were graded.
- **Result** (judge_v5, `score.py`): 15 of 30, against 16 with reviewer_v6 and 15 for the tagger alone. D1 22, D2 30, D3 21, D4 30, D5 28, D6 29, D7 30.
- **Did the change do its job**: yes. 7 words added, 0 failed by the judge (reviewer_v6: 93 added, 3 failed). 23 tags removed instead of 85, and 6 of the 11 tags the judge had failed were among them (reviewer_v6: 85 removed).
- **The judge isn't steady**: on 4 of the 20 regraded listings it changed its mind about words that were in both versions. florals/12 (plants, stamped, distressed) and geometric/23 (stars) went from pass to fail for such words. So 1 to 3 listings of difference says nothing.
- **What still fails**: D3 on 9 listings. Most name a short pattern or technique list, which the tagger wrote that way: it averages 3.3 pattern tags in v9, 4.2 in v5, when D3 passed 28 of 30. v6 took the target number for these two lists away.
- **Earlier rulings carried over** (free): 7 of the 22 complaints had already been ruled on for the same design. The human accepts damask on florals/3 and a repeated faux on textures/60, but florals/3 also fails for a short pattern list and the human agreed that textures/60 has too few pattern tags, so the score with rulings is 15 so far. The other 15 complaints are open.
- **One file for all rulings** (`data/labels/rulings.json`): they were saved per run, in six files that no score read, so the same complaint came back as a fail in later runs (a repeated faux was overruled in five rounds). `score.py` now also prints the score with rulings, for every version: v4 9, v6 10, v7+reviewer_v1 19, v7+reviewer_v2 20, v9+reviewer_v6 17, v9+reviewer_v6+fill_v3 16; the others don't change. Runs whose fails weren't all ruled on could still go up.
- **No step filled short lists in this run**: 8 listings kept a list under 3 tags. Of the 6 that failed D3 for a short list, 4 were under 3; florals/7 and geometric/18 had exactly 3, so a refill wouldn't start for them.
- **Why v9's lists are short**: the prompt says 3 to 5 pattern and technique tags, and the model mostly stops at exactly 3 (about 3.3 on average), some of them guesses made to reach 3 (lattice and trellis on fans). When the second look takes one out, 2 are left.
- **Next step** (`tagger_a_v10` + `reviewer_v8`), the human's plan: the tagger should find all the right words in its first pass, and the second look should do the filling, with no refill step.
  - Tagger: the number targets stay as they are (the human's decision: about 5, and 3 to 5 for pattern and technique). What changes is how it finds the words: one category at a time, looking at the image again for each, until nothing more is to see; for pattern and technique by answering questions about the image (kind, placement, direction, density, scale; what it is made with, marks, color, surface); and one last look for missed words at the end.
  - Second look: `reviewer_v7` plus technique words among the obvious ones, and at the end it brings every list under 3 to 3, with obvious approved words only. When it can't, it says why. The run records every list that stays under 3, with that reason and the words code refused (`short_lists` in run.json), and prints them.
  - `fill_next`, an obvious-only refill written the same day, is dropped without a run.
  - Left out: close moods and repeated title words already in the listing.

### Iteration 16: All the right words in the first pass (tagger_a_v9 -> v10, reviewer_v7 -> v8)
- **Date**: 2026-12-19
- **Phase**: B (tagger)
- **Change**: two at once, the human's plan. The tagger goes one category at a time and answers questions about the image for pattern and technique; the number targets are unchanged. The second look can add technique words and brings lists under 3 to 3 itself, so there is no refill.
- **Run**: data/runs/tagger_a_v10_..._20261219-223408+reviewer_v8_20261219-224018 (second look $1.40).
- **Result** (judge_v5, `score.py`): 16 of 30, 17 with earlier rulings carried over. Against 15 (reviewer_v7) and 16 | 17 (reviewer_v6 + fill_v2). D1 22, D2 30, D3 25, D4 30, D5 28, D6 28, D7 30. 11 bad tags of 1,184.
- **What worked**: the tagger's lists no longer stop at 3 (exactly 3 pattern tags on 4 listings, was 13; technique 3, was 14), the averages rose from 3.3 to 3.7 and 3.9, and D3 rose from 21 to 25. Only 3 lists were under 3 and 2 were filled. The second look added 9 words and the judge failed none.
- **What didn't**: D1 stays at 22. Some new bad words come from the new questions: dense on an open layout (florals/10), symmetrical on randomly colored squares (holiday/45), silhouette on starbursts (holiday/37). The second look kept all 11 bad words; on kids/25 two of them (block print, stamped) had already been ruled bad on that design in v5.
- **Where the score is stuck**: the last four setups gave 15 to 16. With rulings, 11 of the 13 fails break a single rule. 6 fail only D1, 4 of them for one word (chinoiserie, symmetrical, madras, deep tone).
- **Monoline banned again** (the human's decision, 2026-12-19, after this run): back on the never-use list, off the approved list, and no longer dropped from the judge's bad tags. Scores recounted for every version; only two change, both for geometric/16: v9 + reviewer_v6 is 15 | 16 with rulings (was 16 | 17), and v9 + reviewer_v6 + fill_v3 is 14 | 15 (was 15 | 16). The judge missed some monoline tags, but those listings fail anyway, so counting them too gives the same scores. Scores in older entries are from before this. In `tagger_a_next` (not run) this is the only change so far.
- **Written for the next second look** (run as `reviewer_v9`, iteration 17; two changes the human asked for): (1) every tag, in every category, stays only when the second look can point to what makes it true in the image. What counts depends on the category: a mark for technique, the structure for pattern, a feature of that very look for style, and for theme, mood and use the colors or subject that bring it to mind. reviewer_v6 also asked for evidence on every tag and removed 85 tags, 9 of them bad, mostly with "none" as evidence; so now a tag goes only when the model also says what it sees there instead, and code keeps it otherwise. (2) The moods are compared pair by pair, and of two that a buyer would be just as happy with, the better fit stays; code never removes both. Of the 13 fails left with rulings, 8 have a wrong tag and geometric/21 has two close moods; 2 of those 8 (florals/10, holiday/37) also fail for something else.
- **Next step**: the human's two changes to the second look, on the same v10 listings (iteration 17).

### Iteration 17: Point to it, in every category (reviewer_v8 -> v9)
- **Date**: 2026-12-19
- **Phase**: B (second look)
- **Change**: two, both the human's. Every tag has to be pointed to in the image, and one goes only when the model also says what it sees there instead. Moods are compared pair by pair, and of two close ones one goes. The tagger didn't run again.
- **Run**: data/runs/tagger_a_v10_..._20261219-223408+reviewer_v9_20261219-231051 (second look $1.80, judge $1.02).
- **Result** (judge_v5, `score.py`): 12 of 30, 14 with earlier rulings carried over, against 16 | 17 for reviewer_v8 on the same listings. D1 22, D2 30, D3 20, D4 30, D5 28, D6 29, D7 30.
- **The comparison is weaker than it looks**: 8 listings have the same title, tags and description in both runs, and the judge changed its verdict on 3 of them (florals/10 fail to pass; florals/5 and kids/35 pass to fail), at temperature 0. Of the 6 listings that went from pass to fail, 1 clearly did because of the second look (kids/28: sketch was removed and the judge then found 3 technique tags too few). Differences of a few listings between earlier versions may be luck too.
- **Did the change do its job**: partly. 43 tags removed (16 in v8). It caught 4 of the 11 words the judge had failed in v10 (silhouette, madras, bamboo, straw) and kept 7 (dense, symmetrical, chinoiserie, deep tone, and block print, stamped and textured on kids/25), each with something it pointed to. Pointing doesn't help when the model sees support for a wrong word. 6 moods went as too close to another, geometric/21 (upbeat, lively) included; the human has not checked the pairs. At least one removal is wrong: hand-painted on geometric/18, whose stripes have uneven painted edges.
- **Side effect**: removals leave lists at 3, the number the second look fills up to, and the judge often finds 3 too few. Leaving out textures, the judge failed D3 on 9 of the 26 listings whose shortest list had exactly 3 tags (both runs together), and on none of the 20 whose shortest list had 4 or more.
- **Second grading** (same listings, same judge, $2.08; in data/runs/regrades/, so the official scores stay the first ones): reviewer_v8 13 (first 16) and reviewer_v9 13 (first 12); with rulings 14 (17) and 13 (14). Averages 14.5 and 12.5. The verdict changed on 12 of 60 listings (3 of reviewer_v8's, 9 of reviewer_v9's), so a gap of 2 to 4 listings between two versions shows nothing. That holds for the earlier iterations too, which were graded once.
- **What the judge is sure of**: with rulings applied, 8 designs failed all four gradings: geometric/14 (laurel in the description), geometric/16 (chinoiserie), geometric/18 (Terracotta in the title, 3 of 4), holiday/45 (symmetrical, 3 of 4), holiday/48 (madras, then a pattern list of 3), kids/25 (block print, stamped, textured), textures/51 (bamboo and straw, then hatching and a subject list of 2), textures/60 (wallpaper as a use tag; its other complaint, faux plaster, is overruled). Even without any luck, these listings can't get past 22 of 30 until those are fixed.
- **Next step**: fix the 8 sure fails first, tested on those 8 alone (iteration 18).

### Iteration 18: Four fixes for the 8 sure fails (reviewer_v9 -> v10), test on 8 designs
- **Date**: 2026-12-20
- **Phase**: B (second look)
- **Change**: four, the human's go-ahead. (1) The description is checked too. (2) A color stays in the title only when it describes the whole design; product words on their own (wallpaper, fabric) are banned in code. (3) For a narrow word it asks whether a plainer word fits just as well; grain alone is no mark of a print process. (4) Short lists are filled to 4 (the human's choice; the tagger's targets are unchanged).
- **Run**: data/runs/tagger_a_v10_..._20261219-223408+reviewer_v10_20261219-235745, only the 8 designs, second look $0.68, graded twice for $0.52. Not comparable with runs on 30.
- **Result** (judge_v5): 4 of 8, then 2 of 8 on the second grading; with rulings 4 and 3. All 8 had failed all four gradings of iterations 16 and 17 (with rulings); each had passed at least once in an older version. Passed both times: geometric/18 and holiday/48, and holiday/45 with rulings (seasonal is allowed there). Once: kids/25.
- **What worked**: Terracotta left the title, symmetrical, madras, block print, stamped and textured were removed, check was added to holiday/48, and wallpaper was taken out by code.
- **What didn't, and why**:
  - The description check never ran. The code had never sent the description to the model, and the question was optional, so all 8 answers left it empty.
  - The plainer-word question was answered for 2 tags in all. Chinoiserie, grandmillennial and hatching stayed, pointed to with "common in that style".
  - textures/51 keeps 2 subject tags: the model said nothing more is drawn, although octagons are.
  - A slip in the code also let the old refill run on textures/60.
- **Fixed since, not run** (`reviewer_next`): the description is sent, both questions have to be answered, "it is common in that style" points to nothing, the short lists go back to what the model said it saw, tags that code bans are taken out before the model counts, and the refill stays off.
- **Next step**: the same test on the 8 designs.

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
