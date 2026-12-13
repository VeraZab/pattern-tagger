# Plan

## Decisions so far (2026-12-03)

- **Input is images.** Synthetic images are generated once with an image model,
  saved, and reused in every run, including Phase B. One-time cost estimate for
  60 images: under $1 (cheap tier) to about $15 (top tier). Check vendor prices
  before choosing a model.
- **Fields are renamed for the domain** (7 fields, see README). Output fields
  mirror real listings (audience, title, tags, description), and supporting
  fields serve the judge.
- **Vocabulary** = Spoonflower's site taxonomy and suggested keywords, plus the
  author's own interior terms (style, room/use, mood).
- **Benchmark** = about 50 real designs, roughly 10 per category, chosen by
  category rather than by sales. Gold tags are written fresh for 20 to 30 of
  them using the vocabulary.
  - The author's old tags are the "before" baseline, not the gold answer.
  - Sales are a side signal only: some designs sold with poor tags, and many
    never sold.
- **Taxonomy coverage** (the share of tags that are real Spoonflower terms) is
  reported as a separate metric next to the rubric, not as a pass/fail dimension.
  It matters because Spoonflower's shop filters miss designs whose tags don't use
  its terms.
- **Baseline is version A** (2026-12-12): the tagger gets no vocabulary. Giving it
  `final_vocabulary.csv` (version B) is a later Phase B iteration.
- **Audience** (2026-12-12): every listing picks interiors and/or makers first.
  Event buyers are reached through occasion words in the use tags.
- **Intended audience** is recorded for every design: saved with each synthetic
  image when it is generated, and noted by the author for each real design. D2
  grades the tagger's audience against it. Scale is not recorded.
- **Variant to test after the baseline:** give the tagger the intended audience
  as an input instead of letting it guess.

## Instructor guidance (2026-12-03) and how this project follows it

1. Suggested doing the original brief as written first, then evolving it.
   **Decision (2026-12-08): skip that and build this customized version
   directly.**
2. Adapting fields and dimensions for your own benchmark is fine.
3. Search for a public benchmark first; if none fits, use your own domain
   data. Record the search in the README.
4. Use the images, but create more varied variations of them.

## Categories (one axis: pattern type), draft

Florals · Geometric · Kids/novelty · Holiday · Textures/blenders

## Dimensions (pass/fail)

See [rubric.md](rubric.md): D1 visual accuracy, D2 right classification,
D3 best words, specific and general mix, D4 consistency, D5 title, D6 description and IP.
Format (title ≤ 66 characters, description ≤ 150, 1 to 5 tags per category) is
checked by code in `schema.py`, not graded.

## Steps

**Before building**
1. Finish the Unit 8 exercises (required before MP1).
2. Build the vocabulary in `data/vocabulary/`. Done.
3. Define the schema. Done (`schema.py`).
4. Write the rubric. Done ([rubric.md](rubric.md)).
5. Pick the benchmark designs and write the gold tags.

**Building**
6. Choose an image model: 5 test images in 2 or 3 models. ← next
7. Generate the 60 synthetic images and save them, each with its intended
   audience.
8. Run the pipeline:
   1. generate listings
   2. gate
   3. label 30
   4. judge
   5. analysis
   6. Phase A
   7. Phase B
   8. benchmark run

## Open

- Search for a public benchmark and record the result in the README.
- Get the options in Spoonflower's three upload dropdowns (Styles, Patterns &
  Techniques, Seasons, Holidays & Occasions). Needed before labeling: you and the
  judge use them, with `final_vocabulary.csv`, to grade D3 word choice. Version A's prompt doesn't use them (only
  spoonflower_style and the broad colors); version B can.
- How to collect suggested keywords: manually, with Claude in Chrome, or via
  the extension.
