# Iteration log, second try

A separate experiment, in parallel with the first try, starting from the baseline `tagger_a_v3`
(the human's decision, 2026-12-20).

**What it should verify**: to be set by the human.

**First change from v3**: what `technique` and `pattern` mean (iteration 2.1).

**Where things are**: the prompt and code are in `step1_generate/`, runs go in `runs/`, and new rulings in
`rulings.json`. The baseline, rubric, judge and scoring are in `shared/`, which is frozen. Nothing here
uses `first_try/`.

`python -m second_try.step1_generate.schema` lists what this try's schema changes from v3's.

## Summary

| # | Change | Tagger prompt | Run | Bad tags | Pass all 7 |
|---|---|---|---|---|---|
| 2.0 | Baseline | tagger_a_v3 | tagger_a_v3_..._20261215-182232 | 66 of 1,242 | 0 of 30 |
| 2.1 | Technique and pattern defined by the look, in words buyers search | tagger_2_v4 | tagger_2_v4_..._20261220-133849 | 60 of 1,237 | 1 of 30 |
| 2.2 | No target number of tags for pattern and technique | tagger_2_v5 | tagger_2_v5_..._20261220-143220 | 47 of 1,167 | 0 of 30 |
| 2.3 | No default words: use and style chosen from the design | tagger_2_v6 | tagger_2_v6_..._20261220-150405 | 37 of 1,168 | 1 of 30 |
| 2.4 | Subject: about 5 as a guide, no other word for a pattern tag | tagger_2_v7 | tagger_2_v7_..._20261220-153831 | 36 of 1,165 | 3 of 30 |
| 2.5 | Subject's general word: no examples, has to fit what's drawn | tagger_2_v8 | tagger_2_v8_..._20261220-155711 | 31 | 3 of 30 |
| 2.6 | No more specific than the design shows | tagger_2_v9 | tagger_2_v9_..._20261220-161109 | 30 | 3 of 30 |
| 2.7 | From 2.5 (2.6 taken out): self-check of each tag against the summary | tagger_2_v10 | tagger_2_v10_..._20261220-165425 | 23 | 2 of 30 |
| 2.8 | Mood: about 5 as a guide, no mood examples | tagger_2_v11 | tagger_2_v11_..._20261220-171215 | 26 | 6 of 30 |
| 2.9 | Mood: when two moods are the same feeling, three worked examples | tagger_2_v12 | tagger_2_v12_..._20261220-181200 | 31 | 3 of 30 |
| 2.10 | From v11: pattern and subject add plain true words before stopping short | tagger_2_v13 | tagger_2_v13_..._20261220-182730 | 32 | 2 of 30 |
| 2.11 | v11 run again, unchanged (how much a run changes by chance) | tagger_2_v11 | tagger_2_v11_..._20261220-183659 | 46 | 2 of 30 |
| 2.12 | From v13: v12's same-feeling mood rule back, with its three examples | tagger_2_v14 | tagger_2_v14_..._20261220-185146 | 37 | 2 of 30 |
| 2.13 | v14 unchanged at tagger temperature 0.2, run twice | tagger_2_v14 | ..._20261220-191221, ..._20261220-191655 | 32, 29 | 5, 6 of 30 |
| 2.14 | Technique: only distinctive features buyers explicitly look for | tagger_2_v15 | tagger_2_v15_..._20261220-203652 | 38 | 3 of 30 |
| 2.15 | Technique: crisp art gets clean lines and graphic; every true distinctive word | tagger_2_v16 | tagger_2_v16_..._20261220-205327 | 35 | 8 of 30 |
| 2.16 | Mood about 3; accent wall only on a statement design; title names what equal subjects share | tagger_2_v17 | tagger_2_v17_..._20261220-211452 | 38 | 3 of 30 |
| 2.17 | The judge's rules the prompt never stated clearly (title subjects, the right kind, vague words, title words) | tagger_2_v18 | tagger_2_v18_..._20261220-213646 | 21 | 6 of 30 |
| 2.18 | The audience steers title and tags only among words true of the design | tagger_2_v19 | tagger_2_v19_..._20261220-220342 | 25 | 5 of 30 |

## Entries

### Iteration 2.0: Baseline
- **Date**: 2026-12-20 (the run is from 2026-12-15; nothing new was run or graded)
- **Run**: shared/baseline_v3/tagger_a_v3_fal-google-gemini-3.8-flash_20261215-182232, the 30 labeled designs
- **Result, judge** (judge_v5, `score.py`): 0 of 30 pass all 7, failure rate 100%.
- **Result, human** (`shared/step3_human_labels/baseline_human.json`, current labels): 0 of 30 pass all 7. With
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

### Iteration 2.1: What technique and pattern mean (tagger_a_v3 -> tagger_2_v4)
- **Date**: 2026-12-20
- **Change**: the prompt now says what `technique` and `pattern` mean: how the design looks, in words a buyer
  would search, only what can be pointed to in the design. Technique doesn't say how the file was made, and
  for crisp, evenly colored art describes that look (clean lines, graphic). Pattern leaves out allover. Two
  different words for the same look are fine in these two categories (the human's decision). The two field
  descriptions in `schema.py` changed to match. Nothing else changed.
- **Prompting technique**: context (what the labels mean), plus rules with their reasons.
- **Why**: these two categories held 49 of v3's 66 bad tags, 34 of them about the file or allover.
- **Expected**: those words gone, bad tags down to about 32, up to 10 of 30 passing D1, if nothing replaced them.
- **Run**: second_try/runs/tagger_2_v4_fal-google-gemini-3.8-flash_20261220-133849, the same 30 designs (tagger $1.88, judge $0.98).
- **Result** (judge_v5, `score.py`): 1 of 30 pass all 7 (was 0), failure rate 97%. Bad tags 66 -> 60.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v3 | 3 | 30 | 11 | 29 | 22 | 30 | 30 |
| v4 | 6 | 29 | 10 | 30 | 21 | 27 | 30 |

| Bad tags by cause | v3 | v4 |
|---|---|---|
| Says how the file was made | 19 | 2 |
| Allover | 15 | 0 |
| Not true of the design | 12 | 31 |
| Too vague or technical to search | 14 | 21 |
| Accent wall on a quiet design | 6 | 6 |

- **What worked**: the words the change was aimed at are gone, 34 -> 2. In technique and pattern together, bad
  tags fell from 49 to 34. Lists didn't get shorter (4.3 and 4.2 tags).
- **What didn't**: other wrong words took their place: matte, hard edge, crisp lines in technique; lattice,
  trellis, harlequin, madras in pattern. One design, holiday/48, has 9 of the 60.
- **Caveat**: one run each, at temperature 0.7. The categories the change didn't touch went from 17 to 26 bad
  tags, so part of the movement is chance. D3, D5 and D6 moved by 1 to 3 designs, which can be chance too.
- **Decision**: to be set by the human.

### Iteration 2.2: No set number of pattern and technique tags (tagger_2_v4 -> tagger_2_v5)
- **Date**: 2026-12-20
- **Change**: pattern and technique are out of the "about 5 tags" rule, in the prompt and in the schema's field
  descriptions. New: two true words beat five with a guess; to add more, use plainer words for the same look,
  never the name of a similar print or technique.
- **Prompting technique**: contradiction audit. v4 asked for about 5 tags and for only what can be pointed to.
- **Why**: in those two categories, untrue tags had grown 7 -> 19 and vague ones 8 -> 13.
- **Keep rule set before the run**: those 32 drop clearly, and D3 doesn't fall below 10.
- **Run**: second_try/runs/tagger_2_v5_fal-google-gemini-3.8-flash_20261220-143220, the same 30 designs (tagger $1.85, judge $0.97).
- **Result** (judge_v5, `score.py`): 0 of 30 pass all 7 (was 1), failure rate 100%. Bad tags 60 -> 47.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v4 | 6 | 29 | 10 | 30 | 21 | 27 | 30 |
| v5 | 10 | 30 | 8 | 30 | 20 | 29 | 30 |

| Bad tags in pattern and technique | v4 | v5 |
|---|---|---|
| Not true of the design | 19 | 3 |
| Too vague or technical to search | 13 | 9 |
| Says how the file was made | 2 | 4 |
| All | 34 of 255 | 16 of 181 |

- **What worked**: the 32 fell to 12. Not only because the lists are shorter: 9% of these tags are bad, was 13%.
- **What didn't**: lists got shorter (pattern 4.2 -> 2.9, technique 4.3 -> 3.1), and 4 designs now fail D3 only for
  that. D3 is 8, under the keep rule's 10, though a change of 2 can be chance.
- **Seen elsewhere**: accent wall in the title of a quiet design, 1 -> 7. Nothing about titles was changed.
- **Biggest problem now**: two moods that mean the same, on 17 designs. Without it D3 would be 24.
- **Decision**: to be set by the human.

### Iteration 2.3: No default words (tagger_2_v5 -> tagger_2_v6)
- **Date**: 2026-12-20
- **Change**: the line that named accent wall, powder room, quilt and blender per buyer is gone, and `use` is now
  explained: chosen from how bold, how large and what's drawn. `style` no longer falls back on retro, rustic,
  traditional. The title rule no longer names Nursery, Quilt, Accent Wall. Bracketed words are examples, not defaults.
  The schema has the same edits.
- **Prompting technique**: context (what `use` means), with the reason.
- **Why**: in 2.2 accent wall was on all 16 interiors listings and the judge rejected it on 11.
- **Run**: second_try/runs/tagger_2_v6_fal-google-gemini-3.8-flash_20261220-150405, the same 30 designs (tagger $1.75, judge in the run folder).
- **Result** (judge_v5, `score.py`): 1 of 30 pass all 7 (was 0), failure rate 97%. Bad tags 47 -> 37.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v5 | 10 | 30 | 8 | 30 | 20 | 29 | 30 |
| v6 | 8 | 29 | 10 | 30 | 28 | 30 | 30 |

| Listings that use the word (tag or title) | v5 | v6 |
|---|---|---|
| accent wall | 16 | 10 |
| powder room | 12 | 11 |
| quilt (quilting and baby quilt included) | 14 | 16 |
| blender | 10 | 9 |
| traditional | 19 | 9 |
| rustic | 13 | 8 |

- **What worked**: titles (accent wall on a quiet design 7 -> 0, D5 20 -> 28) and style (bad tags 6 -> 1).
- **What didn't**: the use tags. Accent wall left the titles but went into the tags (5 -> 9 listings, 4 of them rejected,
  as before). Powder room, quilt and blender barely moved.
- **D1**: 10 -> 8 although 10 bad tags fewer; a change of 2 can be chance. On florals/10 and florals/2 it is accent wall
  moving from the title (D5) to a tag (D1).
- **Biggest problem now**: too vague or technical words, 21 of the 37 bad tags on 12 designs, 10 in subject and 8 in
  technique. Without them D1 would be 18.
- **Decision**: to be set by the human.

### Iteration 2.4: Subject without filler (tagger_2_v6 -> tagger_2_v7)
- **Date**: 2026-12-20
- **Change**: in `subject`, about 5 is a guide, not a quota (stop when you run out of drawn things with a name a buyer
  types); a shape whose plain name is already a pattern tag is not renamed in `subject`; still name every drawn thing
  and end with a plain general word (flowers, animals, shapes). The schema has the same edits.
- **Prompting technique**: contradiction audit ("about 5" and "other words than the pattern tags" against "words a
  buyer would type"), with the reason.
- **Why**: in 2.3, vague words were the biggest D1 reason (21 of 37 bad tags), 10 of them in subject.
- **Run**: second_try/runs/tagger_2_v7_fal-google-gemini-3.8-flash_20261220-153831, the same 30 designs (tagger $1.82, judge $1.01).
- **Result** (judge_v5, `score.py`): 3 of 30 pass all 7 (was 1). Bad tags 37 -> 36.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v6 | 8 | 29 | 10 | 30 | 28 | 30 | 30 |
| v7 | 13 | 30 | 8 | 30 | 24 | 28 | 30 |

- **Aimed at, vague subject words**: 10 -> 10 bad tags. The old ones are gone (orthogonal lines, nested polygons,
  intersecting bands, glimmer, boxes...), but "shapes", the example in the new line, is now on 9 subject lists and
  rejected on 5. Without it, 5.
- **Also in subject**: untrue words 4 -> 0 (anaconda, viper, heifer, blobs).
- **D1**: 8 -> 13 (9 designs fixed, 4 new, these for other categories).
- **What got worse**: D3, 10 -> 8. Too few tags, or only one kind, 6 -> 11 designs; subject is short or all general on
  4 of them (geometric/21: polygons, shapes; holiday/48: lines, grid, shapes). D5 28 -> 24 and D6 30 -> 28 can be chance.
- **Decision**: to be set by the human.

### Iteration 2.5: Subject's general word without examples (tagger_2_v7 -> tagger_2_v8)
- **Date**: 2026-12-20
- **Change**: "end with a plain general word (flowers, animals, shapes)" became "end with a plain general word a buyer
  would search for what's drawn. It has to narrow the search: a word that would fit almost any design tells a buyer
  nothing." No example words (the human's call: an example list is how "shapes" got handed out in 2.4). Same in the schema.
- **Prompting technique**: a rule with its reason.
- **Run**: second_try/runs/tagger_2_v8_fal-google-gemini-3.8-flash_20261220-155711, the same 30 designs (tagger $1.71, judge in the run folder).
- **Result** (judge_v5, `score.py`): 3 of 30 pass all 7 (was 3). Bad tags 36 -> 31.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v7 | 13 | 30 | 8 | 30 | 24 | 28 | 30 |
| v8 | 13 | 30 | 10 | 30 | 25 | 29 | 30 |

- **Aimed at, vague subject words**: 10 -> 5 bad tags. "shapes" in subject 9 -> 4 listings.
- **What got worse in subject**: untrue words 0 -> 4 (stone bridge, foal, bamboo, arches); in 2.3 it was 4, so this
  can be chance.
- **D1** stays 13: 4 designs fixed, 4 new (accent wall back on 2, untrue style or technique on 3).
- **D3** 10 -> 8 -> 10: too few tags 11 -> 7 designs; subject short on 2 (holiday/37, holiday/48).
- **Decision**: to be set by the human.

### Iteration 2.6: No more specific than the design shows (tagger_2_v8 -> tagger_2_v9)
- **Date**: 2026-12-20
- **Change**: one rule for every tag category: "Name a thing, a look or a technique only as specifically as the design
  shows it. When you can't tell which kind it is, use the plainer word for it, because a buyer who searches the
  specific word and finds something else leaves." No example words. Same sentence in the schema.
- **Prompting technique**: a rule with its reason.
- **Run**: second_try/runs/tagger_2_v9_fal-google-gemini-3.8-flash_20261220-161109, the same 30 designs (tagger $1.84; judge $0.38 + $0.64: fal refused the judge after
  11 designs until the human topped up the account, then the other 19 were graded with the same judge).
- **Result** (judge_v5, `score.py`): 3 of 30 pass all 7 (was 3). Bad tags 31 -> 30.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v8 | 13 | 30 | 10 | 30 | 25 | 29 | 30 |
| v9 | 13 | 29 | 9 | 30 | 26 | 30 | 30 |

- **Aimed at, untrue words in every category**: 12 -> 15 bad tags. Fewer in subject (4 -> 1) and style (4 -> 2), but new
  ones in pattern (0 -> 4), mood (0 -> 2), color and theme (0 -> 1 each). The fix didn't work.
- **D1** 13 for the third run in a row, with 4 to 6 designs swapping each time: the untrue words are one-offs on
  different designs, not one habit.
- **Decision**: to be set by the human.

### Iteration 2.7: Self-check, from 2.5 (tagger_2_v8 -> tagger_2_v10)
- **Date**: 2026-12-20
- **Change**: the human took out 2.6's rule (it didn't help) and started from tagger_2_v8. One rule added: "Check each
  tag against your `design_summary` before you write it: keep it only if you can point to what shows it there. If
  you can't, drop it instead of swapping in another guess, because a tag that isn't true of the design brings buyers
  who leave." Same check in the schema. One call: the tagger checks as it writes, it can't revise afterwards.
- **Prompting technique**: self-check (a one-call form of the course's self-evaluation).
- **Run**: second_try/runs/tagger_2_v10_fal-google-gemini-3.8-flash_20261220-165425, the same 30 designs (tagger $1.80, judge $1.03).
- **Result** (judge_v5, `score.py`): 2 of 30 pass all 7 (was 3). Bad tags 31 -> 23, the fewest so far.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v8 | 13 | 30 | 10 | 30 | 25 | 29 | 30 |
| v10 | 16 | 30 | 7 | 30 | 24 | 29 | 30 |

- **Aimed at, untrue words in every category**: 12 -> 12 bad tags, but on fewer designs (9 -> 6); two designs hold 7
  of them (textures/51: 4, kids/25: block print, linocut, stamped, as in v8 and v9).
- **Also fell**: vague words 11 -> 7, file words 3 -> 0.
- **D1** 13 -> 16, the best so far; a change of 3 can still be chance.
- **What got worse**: D3 10 -> 7 (moods that mean the same 14 -> 16 designs, too few tags 7 -> 11); tag counts did not
  drop (pattern 3.1 -> 3.2, technique 3.2 -> 3.4), so the self-check didn't shorten the lists.
- **Decision** (the human, 2026-12-20): keep tagger_2_v10, for the fewest bad tags so far (31 -> 23) and the best D1.
  Watch D3 in the next run: its drop does not come from shorter lists.

### Iteration 2.8: Mood without filler (tagger_2_v10 -> tagger_2_v11)
- **Date**: 2026-12-20
- **Change**: in `mood`, about 5 is a guide, not a quota: "name each different feeling the design gives, and stop when
  the next one would be a feeling you've already named, because a buyer searching it finds the same designs". The
  mood examples are gone (the schema's "playful… fun" and "cute" were the pairs the judge fails most; the prompt's
  ordering example ended "romantic, nostalgic, then cute"). Same in the schema.
- **Prompting technique**: contradiction audit ("about 5 tags" and our own examples against "no tag that is only a
  synonym").
- **Run**: second_try/runs/tagger_2_v11_fal-google-gemini-3.8-flash_20261220-171215, the same 30 designs (tagger $2.02, judge $1.01).
- **Result** (judge_v5, `score.py`): 6 of 30 pass all 7 (was 2), the most so far. Bad tags 23 -> 26.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v10 | 16 | 30 | 7 | 30 | 24 | 29 | 30 |
| v11 | 16 | 30 | 15 | 30 | 27 | 28 | 30 |

- **Aimed at, moods that mean the same**: 16 -> 11 designs. Mood lists of exactly 5: 28 -> 22. What's left is mostly
  one cluster (calm, serene, peaceful, tranquil, restful) and sophisticated with refined.
- **What got worse in mood**: nothing. Too few tags 11 -> 8 designs.
- **D3** 7 -> 15, the best so far.
- **Bad tags 23 -> 26** come from other categories (accent wall 4 -> 6 designs, vague technique words); mood has none.
- **Decision** (the human, 2026-12-20): keep tagger_2_v11; tagger_2_v12 starts from it.

### Iteration 2.9: Same-feeling moods, with examples (tagger_2_v11 -> tagger_2_v12)
- **Date**: 2026-12-20
- **Change**: under the mood rule: "Two moods are the same feeling when a buyer searching one would be just as happy
  with designs tagged the other. Keep the one that fits best," then three before/after examples on made-up designs
  (a misty watercolor lake, a lemon and orange citrus toss, a gold-veined marble). The schema gets the test only. No
  word list to keep up (the human's call).
- **Prompting technique**: few-shot examples, with the judge's test as the definition.
- **Run**: second_try/runs/tagger_2_v12_fal-google-gemini-3.8-flash_20261220-181200, the same 30 designs (tagger $1.88, judge $1.03).
- **Result** (judge_v5, `score.py`): 3 of 30 pass all 7 (was 6). Bad tags 26 -> 31.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v11 | 16 | 30 | 15 | 30 | 27 | 28 | 30 |
| v12 | 9 | 30 | 14 | 30 | 25 | 29 | 30 |

- **Aimed at, moods that mean the same**: 11 -> 6 designs. Mood lists of 5: 22 -> 16.
- **What got worse**: D1 16 -> 9 (11 designs new, 4 fixed), from technique words (9 -> 15 bad tags: clean lines,
  illustrated, watercolor, pencil sketch...) and pattern words (3 -> 6: ditsy, vine toss). The example words did not
  leak (watercolor in technique 0 -> 1, toss in pattern 7 -> 6, no lake, citrus or marble). D3 15 -> 14: too few tags
  8 -> 11 designs.
- **Unclear**: a D1 swing of 7 is bigger than earlier chance swings (up to 4), but no change in v12 touches technique or
  pattern. Running v12 again would tell.
- **Decision** (the human, 2026-12-20): not kept; tagger_2_v13 starts from tagger_2_v11 (v12 not run again).

### Iteration 2.10: Plain true words before stopping short (tagger_2_v11 -> tagger_2_v13)
- **Date**: 2026-12-20
- **Change** (from v11; v12 not kept): "no target number" for pattern and technique became "no target number for
  guesses", without example words. New rule: "Before you stop short of about 5 in `pattern` or `subject`, add the plain
  words a buyer would also search for what's there: in `pattern`, the broad kind of print, and its scale or arrangement
  when they stand out; in `subject`, every drawn thing you haven't named yet and the general name for what's drawn."
  The same in the schema.
- **Prompting technique**: contradiction audit ("no guesses" against "about 5 when true words exist").
- **Run**: second_try/runs/tagger_2_v13_fal-google-gemini-3.8-flash_20261220-182730, the same 30 designs (tagger $1.76, judge $1.01).
- **Result** (judge_v5, `score.py`): 2 of 30 pass all 7 (was 6 in v11). Bad tags 26 -> 32.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|
| v11 | 16 | 30 | 15 | 30 | 27 | 28 | 30 |
| v13 | 7 | 30 | 16 | 30 | 22 | 28 | 30 |

- **Aimed at, too few tags**: 8 -> 4 designs. Pattern 3.0 -> 3.6 tags a design.
- **What got worse in pattern and subject**: bad tags 8 -> 10; untrue pattern words 3 -> 6 (trailing, medallion,
  lattice, mosaic).
- **Overall**: D1 16 -> 7, the second run in a row from v11 with D1 far below 16 (v12: 9). D3 only 15 -> 16, because
  moods that mean the same are still on 10 designs. D5 27 -> 22 (wrong flower or pattern name, three subjects).
- **Unclear**: two runs from v11 both drop D1 by 7 or more, though neither touched technique or use. v11's 16 may have
  been a lucky run; running v11 again would tell.
- **Checked by the human**: the judge is right on "trailing" (upright hollyhocks, florals/7), "lattice" (fans,
  geometric/14), "mosaic" (loose dots and rings, textures/54) and "crosshatch" (plaid twill, holiday/48). Fair targets.
- **Decision**: to be set by the human.

### Iteration 2.11: v11 run again, unchanged
- **Date**: 2026-12-20
- **Change**: none. The same prompt (tagger_2_v11) and the same schema (checked identical to the first v11 run's), to see
  how much a run changes by chance after v12 and v13 both dropped D1.
- **Run**: second_try/runs/tagger_2_v11_fal-google-gemini-3.8-flash_20261220-183659 (tagger $1.76, judge $1.00).

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 | All 7 | Bad tags |
|---|---|---|---|---|---|---|---|---|---|
| v11 | 16 | 30 | 15 | 30 | 27 | 28 | 30 | 6 | 26 |
| v11 again | 8 | 30 | 12 | 30 | 27 | 29 | 30 | 2 | 46 |

- **By chance alone**: D1 16 -> 8 (16 designs flip), bad tags 26 -> 46, moods that mean the same 11 -> 15 designs,
  too few tags 8 -> 4 designs.
- **What it means**: v11's D1 of 16 was a lucky run, so v12 (9) and v13 (7) did not hurt D1. One run can't show a
  D1 or bad-tag change smaller than about 8. v12's mood fix (6 designs, against 11 and 15) is beyond that; v13's
  too-few-tags fix (4, against 8 and 4) is not.
- **Decision**: to be set by the human.

### Iteration 2.12: Same-feeling moods on top of v13 (tagger_2_v13 -> tagger_2_v14)
- **Date**: 2026-12-20
- **Change** (from v13): v12's mood block back, word for word, right after the mood "about 5 is a guide" rule: "Two
  moods are the same feeling when a buyer searching one would be just as happy with designs tagged the other. Keep the
  one that fits best," with the three examples (misty watercolor lake, lemon and orange citrus toss, gold-veined ivory
  marble). The schema's mood description gets v12's sentence. This is what v13 should have built on.
- **Prompting technique**: few-shot examples, with the judge's test as the definition.
- **Run**: second_try/runs/tagger_2_v14_fal-google-gemini-3.8-flash_20261220-185146, the same 30 designs (tagger $1.78, judge $1.02).
- **Result** (judge_v5, `score.py`): 2 of 30 pass all 7 (was 2 in v13). Bad tags 32 -> 37.

| Passing, of 30 | D1 | D2 | D3 | D4 | D5 | D6 | D7 | All 7 | Bad tags |
|---|---|---|---|---|---|---|---|---|---|
| v13 | 7 | 30 | 16 | 30 | 22 | 28 | 30 | 2 | 32 |
| v14 | 9 | 30 | 13 | 30 | 25 | 30 | 30 | 2 | 37 |

- **Aimed at, moods that mean the same**: 10 -> 10 designs (v12 had 6; v11's two runs 11 and 15). Mood lists of 5
  dropped 29 -> 18, as in v12 (16), but the judge still finds a same-feeling pair on 10: serene + quiet + gentle,
  joyful + cheerful + uplifting, cute + sweet, relaxed + peaceful, inviting + comforting, airy + breezy. In 5 of the 10
  it is a side complaint next to too few tags, repeat or product.
- **What got worse**: too few tags 4 -> 11 designs (v12 also had 11). Pattern back to 3.1 tags a design (v13 3.6, v11
  3.0 and 3.1), so v13's plain-words rule didn't hold here. Bad tags 32 -> 37 (6 designs fixed, 4 new on D1), within
  the run-to-run swing of about 20.
- **Overall**: D1 7 -> 9, D3 16 -> 13, D5 22 -> 25, D6 28 -> 30, all 7 still 2. Worst now: too few tags (11 designs, D3),
  then moods that mean the same (10).
- **Unclear**: v12 and v14 both have the mood block and both have 11 designs with too few tags, against 4 for v13 and
  v11 again. It could be chance, or the mood examples (lists of 3 or 4) may pull other categories short too.
- **Decision**: to be set by the human.

### Iteration 2.13: v14 at tagger temperature 0.2, run twice
- **Date**: 2026-12-20
- **Change**: no prompt change. `DEFAULT_TEMPERATURE` in `tagger.py` 0.7 -> 0.2, so two runs of one prompt should
  agree (the course: compared runs at temperature 0; the brief: the judge colder than the tagger, so 0.2 with the
  judge at 0). Run twice, to see the spread.
- **Runs**: second_try/runs/tagger_2_v14_fal-google-gemini-3.8-flash_20261220-191221 and tagger_2_v14_fal-google-gemini-3.8-flash_20261220-191655 (tagger $1.66 and $1.90, judge $1.05 each).

| Passing, of 30 | D1 | D3 | D5 | D6 | All 7 | Bad tags |
|---|---|---|---|---|---|---|
| v14 at 0.7 | 9 | 13 | 25 | 30 | 2 | 37 |
| v14 at 0.2 | 9 | 21 | 24 | 28 | 5 | 32 |
| v14 at 0.2 again | 14 | 14 | 24 | 30 | 6 | 29 |

- **Did the two runs agree?** No more than at 0.7. Of 30 listings, none came out the same. The tags two runs share:
  36% at 0.2, 39% for v11's two runs at 0.7. Designs that flip pass/fail between the two runs: D1 11 (16 at 0.7),
  D3 15 (15), D5 6 (4), D6 2 (3).
- **Unclear**: whether fal's Gemini 3.8 Flash honors the temperature, and how much of the spread is the judge's own
  (judge_v5 at 0 has changed verdicts on identical listings before, first try iteration 14).
- **Decision**: to be set by the human.

### Iteration 2.14: Technique, only distinctive features (tagger_2_v14 -> tagger_2_v15)
- **Date**: 2026-12-20
- **Change**: technique holds only a distinctive feature buyers would explicitly look for, a look drawn or painted
  by hand included; leaves out what is true of almost any design (illustrated, printed) and edge or finish details.
  No fed words (the "(clean lines, graphic)" and "(watercolor, block print, …)" examples are gone). Technique is
  exempt from ending with a general word, from adding plainer words, and from two words for the same look.
  Textured solids: the texture is what sets them apart. "Faux" is for a material or craft look, not drawn or
  painted art. Prompt and schema.
- **Prompting technique**: contradiction audit, plus a rule with its reason.
- **Run**: second_try/runs/tagger_2_v15_fal-google-gemini-3.8-flash_20261220-203652, temperature 0.2, the same 30 designs (tagger $1.79, judge $1.02). A first try at
  20:31 failed on fal's balance (0 tagged, nothing charged) and was moved out.

| Passing, of 30 | D1 | D2 | D3 | D5 | D6 | All 7 | Bad tags |
|---|---|---|---|---|---|---|---|
| v14 at 0.2 | 9 | 30 | 21 | 24 | 28 | 5 | 32 |
| v14 at 0.2 again | 14 | 30 | 14 | 24 | 30 | 6 | 29 |
| v15 | 11 | 29 | 16 | 26 | 30 | 3 | 38 |

- **Aimed at, technique words buyers never search** (judge fails): 8 and 4 -> 7. Not fixed. The old words mostly
  went (clean lines and graphic 10-12 uses -> 1; block print and linocut 5 -> 2), but new phrases for crisp art
  took their place and fail: crisp lines, clean line art, contour drawing, hard edge, flat color (twice).
- **Kept**: hand-made words (hand painted, hand drawn, painterly, gouache) still on most designs that have the look.
- **Technique tags** 3.5 and 3.1 -> 2.4 a design. The judge's D3 fails technique for stopping short of about 5 on
  5 designs (geometric/14, 16, 18, holiday/48, kids/34): the judge's rule and the tagger's "one is enough" disagree.
- **Overall**: D1, D3 and bad tags within the v14 pair's spread. Untrue style words 1 -> 7 (chinoiserie, danish
  pastel, pop art, americana, folk, retro modern, art deco); style wasn't changed.
- **Decision**: to be set by the human.

### Iteration 2.15: Technique, crisp art named (tagger_2_v15 -> tagger_2_v16)
- **Date**: 2026-12-20
- **Change**: the clause "crisp, evenly colored art too, in the words they would search" is gone (the tagger made
  up phrases for it); instead "Crisp, evenly colored art gets clean lines and graphic, the words buyers search for
  that look" (the human's choice, over vector, which the judge fails every time: 26 of 26). "Use every such word that
  is true, and stop when there are no more" replaces "one is enough". Prompt and schema.
- **Prompting technique**: contradiction audit.
- **Run**: second_try/runs/tagger_2_v16_fal-google-gemini-3.8-flash_20261220-205327, temperature 0.2, the same 30 designs (tagger $1.71, judge $1.04).

| Passing, of 30 | D1 | D2 | D3 | D5 | D6 | All 7 | Bad tags |
|---|---|---|---|---|---|---|---|
| v14 at 0.2 (two runs) | 9, 14 | 30, 30 | 21, 14 | 24, 24 | 28, 30 | 5, 6 | 32, 29 |
| v15 | 11 | 29 | 16 | 26 | 30 | 3 | 38 |
| v16 | 13 | 30 | 16 | 25 | 30 | 8 | 35 |

- **Aimed at, technique words buyers never search**: 7 -> 4 (v14 pair: 8, 4). Made-up crisp phrases gone except
  flat color once (geometric/21). Clean lines on 10 designs, graphic on 8; 3 failed: both on the shaded paper-cut
  floral (florals/10), clean lines on the starbursts (holiday/37, called vague).
- **Technique tags**: 2.4 -> 2.6 a design; hand-made words kept (hand-drawn, painterly, gouache, hand painted).
- **Overall**: 8 of 30 pass all 7, the best at 0.2 (v14 pair 5 and 6); D1 and D3 within the v14 pair's spread.
- **Worst now**: too few tags (8 designs, D3), moods that mean the same (6), untrue style words (5), accent wall (4).
- **Checked by the human** (after the run), on the judge's D1 fails by kind:
  - Untrue style: agrees only on victorian (Halloween cats, holiday/39) and retro (dinosaurs, kids/32); not
    bothered by op art (geometric/20, 21), minimalist (geometric/20), transitional (geometric/21), gothic (textures/55).
  - Technique words buyers never search: none bother the human: clean lines (florals/10, holiday/37), flat color
    (geometric/21), trompe loeil (textures/55).
  - Vague subject words: agrees only on overlapping bands and intersecting lines (plaid, holiday/48); not bothered
    by marks (geometric/18), six sided polygons or linear elements (geometric/21).
  - Untrue pattern: agrees on medallion (florals/3) and lattice (geometric/14); not bothered by trellis (geometric/16).
  - Untrue subject: agrees on all three: gourd (holiday/39), bamboo (textures/51), viper (textures/55).
- **Decision**: to be set by the human.

### Iteration 2.16: Mood, accent wall, theme title (tagger_2_v16 -> tagger_2_v17)
- **Date**: 2026-12-20
- **Change**: three of the easiest fixes, chosen by the human after setting "too few tags" aside as the last one to
  fix: `mood` about 3 as a guide (was about 5, also out of the general "about 5" rule); accent wall only when the
  design makes a statement, with the reason; when several subjects are equally prominent, the title names what they
  share. Prompt and schema.
- **Prompting technique**: contradiction audit, rules with their reasons.
- **Run**: second_try/runs/tagger_2_v17_fal-google-gemini-3.8-flash_20261220-211452, temperature 0.2, the same 30 designs (tagger $1.93, judge $1.03).

| Passing, of 30 | D1 | D3 | D5 | All 7 | Bad tags |
|---|---|---|---|---|---|
| v16 | 13 | 16 | 25 | 8 | 35 |
| v17 | 10 | 16 | 23 | 3 | 38 |

- **Aimed at, all three improved**: moods that mean the same 6 -> 2 designs (moods 4.5 -> 3.0 a design); accent
  wall on 10 -> 6 designs, failed 4 -> 2 (the faux plaster, textures/60, still gets it, as in every run); title
  should name the theme 2 -> 1 (Woodland Animals and Dinosaur now; holiday/43 now lists four subjects instead).
- **What got worse**: at about 3 moods the judge calls mood too short: "too few tags" 8 -> 13 designs, so D3 stays
  at 16. Titles: names something not in the design 1 -> 3, leaves out a main subject 0 -> 2 (Jack O Lantern without
  the cats), Accent Wall in a quiet title once. New D1 fail: ditsy on large motifs, 3 designs.
- **Overall**: worse, 8 -> 3 pass all 7, though D1 and D3 stay within the v14 pair's spread at 0.2.
- **Decision**: to be set by the human.

### Iteration 2.17: The judge's rules in the prompt (tagger_2_v17 -> tagger_2_v18)
- **Date**: 2026-12-20
- **Change**: a check of the prompt against the judge's rubric found five rules the judge grades but the prompt
  never stated clearly. The second try started from tagger_a_v3, written before the rubric was frozen; the first
  try did this alignment in its iteration 6 (tagger_a_v4), the second try never had. Added, each with its reason,
  prompt and schema: which subjects a title names (the main one, two when two lead, else what they share; never
  more than two or a background motif; replaces v17's theme-only rule); a kind of flower, animal or print only when
  the design clearly shows that kind, else the broader word, in tags and title; no tag that would fit almost any
  design or is too technical to type, in any category; Accent Wall in a title only on a statement design; every
  title word true and searched. Also the abstract subject line says "what is drawn", not "shapes or marks", which
  clashed with the vague-word rule. Two places where the prompt is stricter than the judge (synonyms outside mood,
  tags sharing a word) were left for later, with the short lists.
- **Prompting technique**: rules with their reasons, from a contradiction audit against the rubric.
- **Run**: second_try/runs/tagger_2_v18_fal-google-gemini-3.8-flash_20261220-213646, temperature 0.2, the same 30 designs (tagger $1.82, judge $1.08).

| Passing, of 30 | D1 | D3 | D5 | D6 | All 7 | Bad tags |
|---|---|---|---|---|---|---|
| v17 | 10 | 16 | 23 | 30 | 3 | 38 |
| v18 | 17 | 15 | 27 | 28 | 6 | 21 |

- **Aimed at**: vague or too technical words 21 -> 12; title fails 8 -> 3 (theme, missing subject and odd word all
  0; wrong kind 3 -> 2: Damask on the Baroque Peony again, Trellis on the Greek key; Accent Wall on the snakeskin).
  "ditsy" still on 7 designs, failed once (was 3).
- **Overall**: bad tags 38 -> 21, the fewest in the second try; D1 17 of 30, the best in the second try. D3 stays
  the main fail (short lists on 14 designs, left for last). D6 30 -> 28: a description that repeats the tags, and
  "botanical" on the cane weave.
- **Decision**: to be set by the human.

### Iteration 2.18: The audience chooses only among true words (tagger_2_v18 -> tagger_2_v19)
- **Date**: 2026-12-20
- **Change**: the opening, from tagger_a_v3, said "let [the audience] steer the title and tags", and the schema said
  it steers "the use and style tags"; in v18, 5 of the 9 untrue tags had a reason about the buyer, not the design
  (safari "buyers frequently search safari...", grandmillennial "appeals to modern traditionalist styling"). Now the
  audience still steers the title and tags so they tell one story with the use tags (the human's wish), but only
  chooses among words true of the design, never adds one because that buyer likes it. Prompt and schema.
- **Prompting technique**: contradiction audit.
- **Run**: second_try/runs/tagger_2_v19_fal-google-gemini-3.8-flash_20261220-220342, temperature 0.2, the same 30 designs (tagger $1.91, judge $1.06).

| Passing, of 30 | D1 | D3 | D5 | D6 | All 7 | Bad tags |
|---|---|---|---|---|---|---|
| v18 | 17 | 15 | 27 | 28 | 6 | 21 |
| v19 | 16 | 10 | 28 | 29 | 5 | 25 |

- **Aimed at, didn't work**: untrue style, theme and use words 5 -> 5 (cottagecore on the fish again, chinoiserie on
  the Greek key, art deco on the arches and the snakeskin, space age on the arches again); accent wall back once
  (Highland cows). Style words a design 4.2 -> 4.1; grandmillennial on 9 -> 8 designs, cottagecore on 8 -> 8.
- **What got worse**: D3 15 -> 10, not from the change as far as can be seen: moods that mean the same 1 -> 5
  designs, a title word repeated as the spoonflower_style tag (modern, earthy), wallpaper as a product word twice,
  ditsy floral and vintage floral beside floral. Untrue words in other categories: pattern words on the line
  geometrics (trellis, lattice, ogee, diamond grid), colors not there (white, brown).
- **Overall**: about the same as v18 (5 vs 6 pass all 7), within what a run changes by chance.
- **Decision**: to be set by the human.

### Noise checks after iteration 2.13 (2026-12-20, not runs: outputs kept outside the repo)
- **Tagger at temperature 0**: florals/2 tagged 3 times with tagger_2_v14 ($0.25). The three listings all differ:
  three titles, and only 32-38% of tags shared, the same as two whole runs at 0.7 or 0.2. Temperature has no
  visible effect on this model through fal, so the tagger can't be made repeatable this way.
- **Judge on identical listings**: v14 at 0.2 (first run) graded again ($1.04). Designs that flip: D1 4, D3 2, D5 2,
  D6 3; all 7 5 -> 7. So the judge adds a few designs of spread; most of it (D1 11-16, D3 15) is the tagger.
- **What it means**: one run can't judge a prompt change. Habits that show up in every run (accent wall on 5-7
  designs, block print and linocut on kids/25, chinoiserie on geometric/16) can still be seen and fixed.

### Held for after iteration 2.3: contradictions found in the prompt
The human chose to make 2.3 only about default words (2026-12-20). Each edit goes in the prompt and the schema:
- **About 5 tags against true, searched words and no synonyms** (28 of 30 listings in 2.2 have exactly 5 moods, 17 fail
  D3 for two that mean the same): "About 5 is a guide, not a quota: stop sooner when the next word would be untrue,
  not something a buyer types, or mean the same as one you have."
- **Subject in an abstract design** (rectilinear paths): "Stop when you run out of shapes that have a name buyers type."
- **End with a general word against only true words**: the general word has to be "just as true".
- **Title**: a word from every category, use included, against a use word only when it clearly fits: take use off the list.
