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

60 designs: 5 pattern types × 6 Spoonflower styles × 2 slots. The 2 slots are
the 2 audiences, except in cells that barely exist in real shops: people don't
wallpaper a room for a season or buy plain solid wallpaper (they paint), so
holiday designs and plain solids are fabric only. A test design in a cell that
doesn't really sell would mark the tagger wrong for a sensible answer.

- **Pattern type** (the brief's 5 categories, 12 each, 20% each):
  1. Florals: flowers and botanicals, like chintz, ditsy or toile florals.
  2. Geometric: shapes and lines, like stripes, checks, arches or triangles.
  3. Kids/novelty: motifs and characters, like foxes, dinosaurs, food or
     vehicles.
  4. Holiday: seasonal and occasion designs, like Christmas, Halloween or
     Easter.
  5. Textures/blenders: low-contrast basics, like speckles, brushstrokes or
     linen looks (for wallpaper: limewash, plaster or grasscloth looks), and
     plain solids (2 of the 12: minimal and modern fabric).
- **Spoonflower style** (10 each): minimal · classic · whimsical · maximal ·
  modern · earthy.
- **Audience** (36 and 24): makers (fabric) · interiors (wallpaper). Each style
  has 6 fabric and 4 wallpaper designs; holidays are all fabric.
- **Abstract vs motif** (30 each): Geometric and Textures are abstract (2 of the
  textures are plain solids), Florals and Kids are motif, and Holiday is one of
  each per style (candy cane stripes vs ornaments). So each style is 5 and 5,
  makers 18 and 18, interiors 12 and 12.
- **Typical vs less typical** (50 and 10): most slots ask for the most typical
  bestseller, which leans toward easy, mainstream designs. So 10 slots (17%) ask
  for a less common but still sellable design: 2 per pattern type (one per
  audience; both fabric for holidays), 1 or 2 per style, never a pilot slot or a plain solid. They were
  chosen before any tagging (#7, 12, 16, 17, 25, 32, 45, 48, 51, 54), so hard
  cases are never added after seeing results.

Each image is saved with its pattern type, intended style, audience, kind
(motif, abstract or solid; solids count as abstract in the split above) and
typicality; any of them can be a segment in the analysis (does the tagger fail
more on less typical designs?).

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
A tile only works in the repeat type it was made for. A code check scores the
seams (opposite edges compared with that repeat's offset) and records the score
with each image. A visible seam doesn't reject a tile: the tagger reads the
design the same either way. In the pilot, also look at each tile repeated in its
layout.

`src/pattern_tagger/image_prompts.py` fills the template for all 60 cells
(`python -m pattern_tagger.image_prompts` prints them). Per cell it sets:

- **audience words:** buyer, audience and industry (fabric and quilters for
  makers; wallpaper and interior designers for interiors);
- **look:** a visual meaning for each Spoonflower style, since words like
  "earthy" or "maximal" are vague to an image model;
- **occasion:** holidays only, rotating Christmas, Halloween, Easter, Valentine's
  Day and fall harvest. Otherwise what to draw is left to the model, so it picks
  the bestseller itself; the duplicate check and the pilot show if it repeats.
- **colors:** three palettes that fit each style, rotated (holidays use the
  holiday's own colors);
- **scale:** small or medium for makers, medium or large for interiors, small
  and low contrast for textures, none for solids.

**Bestseller lookup, per slot:** before a slot is generated, Spoonflower is
searched for it, sorted by Best Selling: product from the audience (fabric or
wallpaper), search words from the style and pattern type ("whimsical kids",
"modern geometric"). The first page sets that slot's look ("playful and cute, in
watercolor storybook scenes"), its single most popular motif family ("woodland
animals"), colors and scale. For a less typical slot, the motif is one that shows
on the same page but less often than the top ones. These replace the defaults (a generic look per
style, style palettes, a scale per audience), never mix with them, so every
prompt line has one source and lines can't contradict. Notes and the search link stay in
`data/bestsellers/slots.json` (git-ignored); each image records the search it
used. Template `image_v2` adds the motif line to `image_v1` (v2 came out closer
to the bestsellers in the first pilot image). `image_v3` adds the less typical
wording; typical slots get exactly v2's text, so images made with v2 stay valid.

**Accepting images:** each image is generated one at a time and reviewed
against a fixed rule, written before the 60 are made:

- **accept** if it matches its slot (style, pattern type, kind, colors, and the
  occasion for holidays), is original (no known design, brand or character), and
  is flat artwork (no mockup, text or watermark);
- seams never count against it (see above), and neither does how the tagger
  does on it: once accepted, an image stays in the set;
- **reject** otherwise, with a one-line reason, and generate the slot again.

Every generation goes in `data/synthetic/attempts.jsonl` with its decision and
reason (`python -m pattern_tagger.review_image <name> accept|reject "reason"`),
rejected slot images are kept in `data/synthetic/rejected/`, and model or
template comparisons stay in `data/synthetic/model_tests/`. So the curation is
visible: what was thrown away, and why. The first six were logged after the fact.

The image prompt is tracked like the tagger prompt: a versioned template
(`prompts/image_v3.txt`), and each image saved with its filled-in prompt, model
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
6. Choose an image model. Done: GPT Image 2 (`openai/gpt-image-2` on fal, medium
   quality). Against Nano Banana 2 on the same prompts it followed the style
   better (a modern geometric came out modern, not boho), had cleaner seams, and
   is a different model family from the tagger (Gemini), so the test data
   doesn't share its blind spots. Slower (minutes per image). Also compared
   with Nano Banana 3 (`google/nano-banana-3`, about $0.06) on 4 prompts: it tiled
   better, but GPT Image 2 was kept: its designs are truer to the real styles
   (judged by eye against the bestsellers), and it's also a different family
   from the tagger. ← pilot next
7. Pilot on 5 designs: generate them with the chosen model, run the tagger, and
   label the 5 listings with the rubric. Accepted pilot images join the
   synthetic set (`data/synthetic/images/`) as their grid slots. The 5 cover the hard cases: a motif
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
