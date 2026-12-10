# Plan

## Decisions so far (2026-12-03)

- **Input is images.** Synthetic images are generated once with an image model,
  saved, and reused in every run, including Phase B. One-time cost estimate for
  60 images: under $1 (cheap tier) to about $15 (top tier). Check vendor prices
  before choosing a model.
- **Fields are renamed for the domain** (5 fields, see README). Output fields
  mirror real listings (title, tags), and supporting fields serve the judge.
- **Vocabulary** = Spoonflower's site taxonomy and suggested keywords, plus the
  author's own interior terms (style, room/use, mood).
- **Benchmark** = about 50 real designs, roughly 10 per category, chosen by
  category rather than by sales. Gold tags are written fresh for 20 to 30 of
  them using the vocabulary.
  - The author's old tags are the "before" baseline, not the gold answer.
  - Sales are a side signal only: some designs sold with poor tags, and many
    never sold.
- **Taxonomy coverage** (the share of tags that are real Spoonflower terms) is
  measured as part of tag searchability. It matters because Spoonflower's shop
  filters miss designs whose tags don't use its terms.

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

## Dimensions (pass/fail), draft

1. Visual accuracy: `design_summary` matches the image
2. Title quality
3. Tag searchability, including taxonomy coverage
4. Interior/SEO mix, based on `tag_rationale`
5. Format compliance
6. IP risk

## Steps

**Before building**
1. Finish the Unit 8 exercises (required before MP1).
2. Build the vocabulary in `data/vocabulary/`. ← next
3. Define the schema: fill it in by hand for 5 real designs, then adjust.
4. Write the rubric: one sentence per dimension saying what "pass" means.
5. Pick the benchmark designs and write the gold tags.

**Building**
6. Choose an image model: 5 test images in 2 or 3 models.
7. Generate the 60 synthetic images and save them.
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

- Spoonflower's title length limit (needed for a validator in `schema.py`).
- How to collect suggested keywords: manually, with Claude in Chrome, or via
  the extension.
