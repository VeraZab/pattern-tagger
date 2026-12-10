# Plan

## Decisions

- **Input is images.** Synthetic images are generated once, saved, and reused
  in every run, including Phase B.
- **Fields:** 5 listing fields (see README). `title` and `tags` are the
  output; the other three serve the judge.
- **Vocabulary:** Spoonflower's taxonomy plus our own research
  (`data/vocabulary/`).
- **Benchmark:** about 50 real designs, roughly 10 per category. Gold tags are
  written fresh for 20 to 30 of them using the vocabulary. The old tags are
  the "before" baseline, not the gold answer.
- **Taxonomy coverage** (the share of tags that are Spoonflower terms) is
  measured as part of tag searchability.
- **Brief:** the customized version is built directly, without doing the
  original brief first.

## Categories

Florals · Geometric · Kids/novelty · Holiday · Textures/blenders

## Dimensions (pass/fail)

1. Visual accuracy: `design_summary` matches the image
2. Title quality
3. Tag searchability, including taxonomy coverage
4. Interior/SEO mix, based on `tag_rationale`
5. Format compliance: title ≤ 75 characters, exactly 13 tags, each ≤ 20 characters
6. IP risk

## Steps

1. Build the vocabulary.
2. Define the schema: fill it in by hand for 5 real designs, then adjust.
3. Write the rubric: one sentence per dimension saying what "pass" means.
4. Pick the benchmark designs and write the gold tags.
5. Choose an image model: 5 test images in 2 or 3 models.
6. Generate the 60 synthetic images and save them.
7. Run the pipeline: generate listings → gate → label 30 → judge → analysis →
   Phase A → Phase B → benchmark run.

## Open

- Search for a public benchmark and record the result in the README.
- How to collect Spoonflower's suggested keywords.
