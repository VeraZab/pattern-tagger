# Judge calibration notes (Phase A)

> Paths here are from before 2026-12-20, when the files were sorted into folders: `data/runs/` is now
> `first_try/runs/` (v3: `shared/baseline_v3/`), `data/labels/` is `shared/step3_human_labels/` or
> `first_try/labels/`, `docs/` is `shared/` or `first_try/`, and `pattern_tagger.<name>` is now in a
> `step` folder. See the [README](../../README.md).

What the human labeler decided while reviewing the judge against the baseline labels.
Each note feeds the next judge prompt; label changes made in review are listed at
the end. The rubric doesn't change for these notes; rubric changes are named.

## Process
1. The human labels 30 listings on the rubric, without seeing the judge.
2. The judge grades the same 30. Agreement per dimension is measured.
3. The human reviews each disagreement side by side (compare page) and decides who
   is right and why. A disagreement often shows a gap between the written rule
   and what the human means (synonyms meant equally close moods, not any
   overlap); the judge applies the words literally, so it surfaces these gaps.
4. Each decision goes to one place:
   - the rule itself was unclear or wrong: a rubric amendment, versioned and dated
     (v2.3 onward);
   - the rule was right but the judge misread it: this file, then the next judge
     prompt;
   - the human's label was wrong by their own rule: the label changes, listed at
     the end with the reason. Test for each change: would the human make the same
     call on a fresh listing, without having seen the judge?
5. Rerun the judge, measure again, log the iteration (`docs/iteration_log.md`).
   Repeat until agreement is 80% or more on every dimension.
6. Two checks before the rubric freezes, both labeled without seeing the judge:
   - about 6 seeded broken listings, two each breaking D2, D4 and D7. These almost
     never fail in the 30, so high agreement there could just mean the judge
     passes everything; the seeds show whether it catches real fails.
   - about 10 fresh listings from the 30 not labeled yet, to show agreement holds
     beyond the listings the judge was tuned on.
7. The rubric freezes; from Phase B on only prompts change, so every tagger
   version is graded against the same rules.

## All dimensions
- The judge must not use what the design was made as (its generation prompt) for
  anything. Since rubric v2.3, D2 doesn't use it either, so judge_v2 won't be
  given it.

## D1 True and useful words
- D1 has two kinds of fail, and the judge prompt keeps them apart:
  - Never searched, on any design: how the file was made, or a word too technical
    for a buyer (vector, digital illustration, flat graphics, hard edge, matte,
    quadrants), or too vague to say anything about the design (illustration,
    illustrated, allover). Also period drama, pen sketch (sketch is enough),
    crisscross (buyers say plaid or check) and frock (buyers say dress). Pattern and technique tags most need this check. These may be
    listed in the prompt as examples.
  - Not true of this design: a real, searched word that doesn't fit what's drawn.
    Chinoiserie fails on a lattice or trellis (textures/51) but is right on a real
    chinoiserie.
    Art deco fails on geometric/20 (rounded 60s/70s shapes, not fans or sunbursts)
    but is right on a real art deco design. Never list these words in the prompt;
    the judge must check them against the image.
- Plain, searchable describing words pass (irregular).
- Theme tags don't have to be drawn: places and moods the palette and look evoke
  pass (southwest and desert on a terracotta and mustard geometric; safari,
  african and desert on an earthy mudcloth-like texture).
- Close shade names pass (cobalt, ultramarine and ink on a dark navy): don't fail
  a color for being a little brighter or darker.
- A broad style that is still true passes (minimalist on a clean geometric).
- A stylized motif can be named for what it resembles: fan arches that read as
  small stylized palms pass fronds, botanical, coastal and nature (geometric/14).
- Themes the subject evokes pass: nautical on a fish toss with no ships or anchors,
  and boho on the same design (kids/25).

## D2 Right classification
- geometric/20 (made as maximal, listed only as earthy): the human passes it. A
  Spoonflower style that truly fits what's drawn is fine even when the intended
  style is missing. Decided as a rubric change: v2.3 (2026-12-16).

## D3 Specific and general
- Colors may overlap and repeat freely (terracotta and rust orange).
- A broad color named in the title (a dominant feature) may repeat as the broad
  color tag: Brown in the title, brown as a tag (textures/54). Rubric v2.6
  (2026-12-17); judge_v2 failed this.
- A subject already named in the title counts as covered; it can't also be a tag
  (judge_v2 failed kids/25 for leaving fish out of the subject tags).
- Near-synonyms fail in mood (sophisticated and elegant), but only equally close
  ones: a buyer searching one would be just as happy with the other (serene and
  tranquil; cheerful and happy). Related moods pass (charming and sweet; groovy and
  funky; warm and inviting). Rubric v2.6 (2026-12-17).
  - Equally close (fail): playful and fun; peaceful, quiet and relaxing; calm and
    peaceful; sweet and cute; relaxed and serene; energetic and lively.
  - Related (pass): opulent and luxurious; stately and formal; warm and cozy;
    inviting and comforting; cheerful and merry; charming and sweet; groovy and funky. Elsewhere, overlapping
  tags are fine (pebbles and circles; wavy lines for a title's Squiggles; wax
  resist for Faux Batik; ethnic for Tribal).
- A different word that contains a title word isn't a repeat (circles with
  Semicircles in the title).
- Related shapes that are still different pass (scallop, fish scale and clamshell),
  and so do overlapping eras (retro and mid century) (geometric/14).
- Overlaps outside mood pass on kids/25 too: marine, aquatic and underwater; ditsy,
  scatter and small scale; nordic with Scandi in the title; scatter with Toss.
- spoonflower_style is a short fixed list: it never needs about 5 tags, and its
  overlap with style tags (modern and contemporary) is ignored.
- Each category should mix specific and general words, mostly specific (about
  70/30), with at least one general word. This replaces the strict
  specific-first order: rubric v2.5 (2026-12-16).
- A category of only specific words fails: kids/29's subject tags are all animals
  (fox, hedgehog, owl...) with no general word like animals.

## D4 Consistency
- Fail only obvious, glaring contradictions. More than one thing can be true:
  mixed style families (bauhaus, scandi, minimalist) and mixed moods
  (sophisticated with groovy and playful) pass, and so does scandi with southwest.
- A plain navy solid tagged calm, dramatic, moody and rustic fails (textures/57).

## D5 Title
- A broad word is fine in the title when it's the best word for its category; it
  fails when a more specific word buyers search is equally true and missing from
  the title. Rubric v2.7 (2026-12-18).
- A title names the main subject, or two when two are clearly the main ones (florals/3:
  cabbage rose and acanthus). With more than two, or none that stands out, it names
  the theme (kids/29 fails for naming fawn, bunny and bear). Rubric v2.7 (2026-12-18).
- Style and look words like Tribal and Boho are fine in a title when true.
- Accent Wall is fine only when the design clearly makes a statement: one for a
  maximalist home, in vivid colors, or very graphic and large scale. Quiet, cozy and
  granny chic designs don't get it, and vintage ones only when they're that bold. Rubric v2.7 (2026-12-18).
  The same goes for the tag accent wall, graded in D1 (right on florals/3,
  florals/7, geometric/16, kids/32 and textures/55; wrong on geometric/14,
  geometric/23, textures/51 and textures/60).
  Right on geometric/18, 20 and 21 and florals/10; wrong on florals/2, a quiet line
  drawing.
- Small secondary motifs (rings, dots) don't belong in the title.
- Look and mood words aren't filler: Gentle and Hand-Drawn are fine. Filler means
  the code's list (in, with, and, the, for). Scandi and Toss are fine title words
  (kids/25).
- A flower or pattern type named in the title must really be the one drawn. Chintz fails
  on florals/7 (not a chintz) and peony on florals/10 (not a peony or a rose); judge_v4
  passed both.
- From judge_v4's title fails (2026-12-18), the human keeps these as passes:
  - a true word for the background or a secondary pattern (Damask on florals/3);
  - true style and mood words (Grandmillennial, Regency, Nostalgic, Storybook);
  - two names for the same subject (Greek Key Meander; Serpent Snakeskin);
  - Trompe Loeil on a 3D-looking snakeskin (titles have no apostrophe, so the
    spelling isn't an error);
  - Watercolor on a soft design that looks a little like it (holiday/42);
  - Floral beside Wildflower Meadow (florals/5): the theme is already named, and it
    isn't a chintz, so no better word is missing.
- geometric/14: the human agrees with the judge's D5 fail, because Geometric is too
  general while Scallop is missing, not because of Palm (a stylized palm
  reads true, see D1).

## D6 Description
- geometric/18: the judge called "organic paper shapes" untrue; the human doesn't
  agree.

## D7 IP safety
- geometric/14: the human keeps "gatsby" (a theme tag) as a pass. The judge is right
  that it names a character and a book, but the book is in the public domain, and
  public-domain references are fine. The rubric's D7 says any character fails, so
  this is a rubric decision: v2.4 (2026-12-16). A public-domain artist passes only
  as "<name> inspired" (william morris inspired); a bare artist name fails.

## Label changes in review
- geometric/20 D1: added art deco and quadrants to the bad tags (the judge named them).
- textures/57 D3: pass -> fail, near-synonyms in mood (sophisticated, elegant).
- textures/57 D4: pass -> fail, calm with dramatic and moody, rustic on a navy solid.
- geometric/14 D5: pass -> fail, Geometric too general (agreed with the judge).
- geometric/14 D3: pass -> fail, calm and serene are near-synonyms in mood.
- kids/29 D3: pass -> fail, no general subject word (rubric v2.5).
- kids/28 D3: pass -> fail, serene and tranquil (equally close moods).
- florals/5 D3: pass -> fail, cheerful and happy (equally close moods).
- textures/49 D3: pass -> fail, peaceful, quiet and relaxing (equally close moods).
- holiday/39 D3: pass -> fail, playful and fun (equally close moods).
- kids/32 D3: pass -> fail, playful and fun (equally close moods).
- textures/60 D3: pass -> fail, calm and peaceful (equally close moods).
- kids/34 D3: pass -> fail, sweet and cute (equally close moods).
- holiday/42 D3: pass -> fail, sweet and cute (equally close moods).
- textures/54 D3: pass -> fail, relaxed and serene (equally close moods).
- geometric/21 D3: pass -> fail, energetic and lively (equally close moods).
- holiday/39 D5: stays a pass (briefly failed under a one-subject rule that was
  loosened to two before any run).
- allover D1: added to the bad tags on the 12 listings that had it unmarked; holiday/39, geometric/23, holiday/42
  D1: pass -> fail.
- holiday/39 D1: creepy added to the bad tags (smiling pumpkins and cats); the judge
  was right.
- textures/60 D1: pass -> fail, accent wall on a plain plaster texture (rubric v2.7).
- holiday/43 D1: lithograph cleared from the bad tags (it fits the old printed card
  look); still fails for illustration, frock and allover.
- crisscross, frock, lithograph and the geometric/14 title were decided on the
  assistant's suggestion, which the human agreed with.
- florals/12 D5: pass -> fail, Botanical while Floral is missing.
- holiday/43 D5: pass -> fail, Floral while Roses is missing.
- geometric/18 D5: pass -> fail, Blobs is odd; Circles and Stripes are missing.
- kids/25 and holiday/37 D3: pass -> fail, no general subject word.
- florals/12 D3: pass -> fail, reproduction fabric is a product word (moved from D1).

## From the 16-listing check (2026-12-18)

Judge clarifications only; judge_v5 and the rubric were not changed.

- On a texture design, a tag may repeat "faux" and the texture's name from the title
  (faux grasscloth on Faux Grasscloth Texture). judge_v5 counted this against c14, which fails D3 anyway for its moods.
- Title calls the human keeps against the judge: Arches for quarter circles in a Bauhaus
  geometric (c04); Preppy and Safari on a hot pink leopard (c09).
- D3 is easy to miss by eye: the human failed 4 of 30 on the first pass and 19 after
  review, then 0 of 16 grading blind and 7 after review.

## Found while improving the tagger (Phase B)

Tag check on tagger_a_v5 (2026-12-18): the human looked at the 33 tags judge_v5 called
bad and agreed on 22. The 11 fine ones are inked, trailing, trellis (on a Greek key),
space age, minimalist, constructivism, seasonal, sewing, mosaic, geometric and trompe
loeil. Only 1 of the 16 listings (holiday/45) had no bad tag left, so the judge names too
many words but is mostly right about which listings fail D1. Answers:
`data/labels/tagger_a_v5_badtags_human.json`. Serigraph, carved, relief and dimensional were
bad on those designs only: they belong on designs that really look that way.

The judge and the rubric stay frozen; these are known differences to keep in mind when
reading the judge's fails. One of them is handled in code: vector and flat, which
the human allowed on 2026-12-19, no longer count as bad tags (`score.py`). All rulings on single
designs are in `data/labels/rulings.json`, and `score.py` gives a second score that uses them.

- Check of the 14 listings judge_v5 still failed after the second look (iteration 10,
  2026-12-18): the human agreed with 15 of 19 fails. The 4 wrong ones: damask on a loose,
  modern take on a damask (florals/3), grid on a honeycomb (geometric/21), daffodil
  (holiday/42), and a description failed for repeating the tags (holiday/48, "too strict").
  Agreed, with a correction: the title of florals/7 needs a pattern word, but not Chintz;
  textures/60 has too few pattern tags, but repeating faux is fine.
  Answers: `data/labels/tagger_a_v7_review_fails_human.json`.
- Whimsical can fit a traditional but charming design, such as a duck pond toile
  (kids/28); it fails only on a clearly formal one, such as a damask (2026-12-18).
  judge_v5 failed it on kids/28 in the tagger_a_v5 run. tagger_a_v6 says never on a
  formal, traditional design, which is too strict: narrow it in the next version.
