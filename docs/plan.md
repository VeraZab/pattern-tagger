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
- **Tags per listing** is a second separate metric: the number of tags, split by
  kind (motif, abstract, solid), to see whether abstracts or solids reach fewer
  searches. If abstracts come out clearly thinner, a shared tag budget (a thin
  category gives its room to richer ones) is a Phase B change to the schema and
  prompt; the rubric stays the same.
- **Baseline is version A** (2026-12-12): the tagger gets no vocabulary. Giving it
  `final_vocabulary.csv` (version B) is a later Phase B iteration.
- **Audience** (2026-12-12): every listing picks interiors and/or makers first.
  Event buyers are reached through occasion words in the use tags.
- **Intended audience and style** are recorded for every design: saved with each
  synthetic image when it is generated, and noted by the author for each real
  design. D2 grades the tagger's audience and spoonflower_style against them.
  Scale is not recorded.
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

## Synthetic design grid

60 designs, one per combination: 5 pattern types × 6 Spoonflower styles ×
2 audiences.

- **Pattern type** (the brief's 5 categories, 12 each, 20% each):
  1. Florals: flowers and botanicals, like chintz, ditsy or toile florals.
  2. Geometric: shapes and lines, like stripes, checks, arches or triangles.
  3. Kids/novelty: motifs and characters, like foxes, dinosaurs, food or
     vehicles.
  4. Holiday: seasonal and occasion designs, like Christmas, Halloween or
     Easter.
  5. Textures/blenders: low-contrast basics, like speckles, brushstrokes or
     linen looks, and plain solids (4 of the 12: minimal and modern, for both
     audiences).
- **Spoonflower style** (10 each): minimal · classic · whimsical · maximal ·
  modern · earthy.
- **Audience** (30 each): makers (fabric) · interiors (wallpaper).
- **Abstract vs motif** (30 each): Geometric and Textures are abstract, Florals
  and Kids are motif, and Holiday is abstract for makers (candy cane stripes, a
  red and green plaid) and motif for interiors (ornaments, pumpkins). So each
  style is 5 and 5, and each audience 15 and 15.

Each image is saved with its pattern type, intended style, audience and kind
(motif, abstract or solid; solids count as abstract in the split above); any of
them can be a segment in the analysis.

Every image must be a **seamless repeat tile** that can be uploaded to
Spoonflower, which then tiles it across products. Each tile is made for one of
Spoonflower's repeat types and saved with it:

- **basic (grid):** the left edge continues into the right edge, the top into the
  bottom;
- **half drop:** the top continues into the bottom, and the right edge into the
  left edge shifted half a tile down;
- **half brick:** the left edge continues into the right edge, and the bottom
  into the top shifted half a tile across.

Tiles are basic repeats by default, since image models handle those best; a few
half drops (for scattered motifs) only if the pilot shows the model can make them.
A tile only works in the repeat type it was made for. A code check compares the
opposite edges with that repeat's offset and rejects tiles with a visible seam
(regenerate those). In the pilot, also look at each tile repeated in its layout.

The image prompt is tracked like the tagger prompt: a versioned template
(`prompts/image_v1.txt`), and each image saved with its filled-in prompt, model
and template version. It changes only before the 60 are frozen (the pilot, or a
failed gate), and every change goes in the iteration log.

## Dimensions (pass/fail)

See [rubric.md](rubric.md): D1 visual accuracy, D2 right classification,
D3 specific and general mix, D4 consistency, D5 title, D6 description, D7 IP safety.
Format (title ≤ 66 characters, description ≤ 150, 1 to 5 tags per category;
in a plain solid, up to 10 colors and empty subject, theme and technique) is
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
7. Pilot on 5 designs: generate them with the chosen model, run the tagger, and
   label the 5 listings with the rubric. The 5 cover the hard cases: a motif
   design, an abstract design, a plain texture, a plain solid and a holiday
   design. Fix whatever the pilot shows (image
   prompts, rubric wording, tagger prompt), then freeze the rubric.
8. Generate the 60 synthetic images from the grid and save them, each with its
   pattern type, intended style, audience and kind.
9. Run the pipeline:
   1. generate listings
   2. gate
   3. label 30, spread across the grid: 5 per style, mixing pattern type,
      audience and kind
   4. judge
   5. analysis
   6. Phase A
   7. Phase B
   8. benchmark run

## Open

- Search for a public benchmark and record the result in the README.
- Get the options in Spoonflower's three upload dropdowns (Styles, Patterns &
  Techniques, Seasons, Holidays & Occasions) for version B and for taxonomy
  coverage. Version A's prompt doesn't use them (only spoonflower_style and the
  broad colors).
- How to collect suggested keywords: manually, with Claude in Chrome, or via
  the extension.
