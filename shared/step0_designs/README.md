# The synthetic designs

How the 60 test designs were planned, made and accepted. The images are in `data/synthetic/`; runs use
`images_294`.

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

`image_prompts.py` fills the template for all 60 cells
(`python -m shared.step0_designs.image_prompts` prints them). Per cell it sets:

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
reason (`python -m shared.step0_designs.review_image <name> accept|reject "reason"`),
rejected slot images are kept in `data/synthetic/rejected/`, and model or
template comparisons stay in `data/synthetic/model_tests/`. So the curation is
visible: what was thrown away, and why. The first six were logged after the fact.

The image prompt is tracked like the tagger prompt: a versioned template
(`prompts/image_v3.txt`), and each image saved with its filled-in prompt, model
and template version. It changes only before the 60 are frozen (the pilot, or a
failed gate), and every change goes in the iteration log.
