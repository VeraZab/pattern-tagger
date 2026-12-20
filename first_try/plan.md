# Plan

> Paths here are from before 2026-12-20, when the files were sorted into folders: `data/runs/` is now
> `first_try/runs/` (v3: `shared/baseline_v3/`), `data/labels/` is `shared/step3_human_labels/` or
> `first_try/labels/`, `docs/` is `shared/` or `first_try/`, and `pattern_tagger.<name>` is now in a
> `step` folder. See the [README](../README.md).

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
  category rather than by sales. Gold listings (audience, Spoonflower style,
  title and tags) are written fresh for 25 of them, 5 per pattern type, using
  the vocabulary.
  - The author's old tags are not the gold answer. Comparing with them as a "before"
    is on hold (2026-12-19, the author's decision); `gold.py` only does it with `--before`.
  - Tags per category (2026-12-14): 1 to 10, about 5 usually; up to 10 is not
    penalized when the extra tags are just as relevant (`tagger_a_v3`, rubric v2.1).
  - No overall limit (2026-12-19, the author's decision): the tagger is not cut down to
    13 tags per listing. It keeps 1 to 10 per category, and the gold comparison is
    read on the full listing.
  - Broad colors (2026-12-15): a broad color tag may repeat a color word (jade
    green, then green). The schema requires a broad color, and D3's no-shared-word
    rule would otherwise forbid it next to a specific shade (rubric v2.1, `tagger_a_v3`).
  - Models (2026-12-16): the tagger is Gemini 3.8 Flash at temperature 0.7; the
    judge is Claude Sonnet 5.5 at temperature 0, both through fal. A different
    model family judges, so the tagger's model never grades its own writing, and
    the judge runs colder than the tagger, as the brief asks.
  - Public domain (2026-12-16, rubric v2.4): public-domain works and characters
    (gatsby) pass D7 as cultural references, unless the name is a known trademark.
    A public-domain artist passes only as "<name> inspired" (william morris
    inspired); a bare artist name reads as the design being by them.
  - Subjects in titles (2026-12-18, rubric v2.7): the title names the main subject, or
    two when two are clearly the main ones; with more than two, or none that stands
    out, the theme. (First set at one subject, loosened the same day before any run.) In the
    tagger since `tagger_a_v4`.
  - Accent Wall in titles and tags (2026-12-18, rubric v2.7): only on a statement
    design: one for a maximalist home, in vivid colors, or very graphic and large
    scale; not a quiet, cozy or granny chic one, and a vintage one only when it's
    that bold. In the tagger since `tagger_a_v4`.
  - Broad words in titles (2026-12-18, rubric v2.7): allowed when the broad word is
    the best one for its category; a fail when a more specific word buyers search
    is equally true and missing from the title. Marketplace guidance (Zazzle, Etsy,
    seller guides) favors specific words plus some broad ones, with no stuffing;
    nothing from Spoonflower on this was found. In the tagger
    since `tagger_a_v4`.
  - Title color as the broad color (2026-12-17, rubric v2.6): a broad color named in
    the title because it's a dominant feature may repeat as the broad color tag, so
    the listing has its required Spoonflower color (Brown, then brown).
  - D3 mix, not order (2026-12-16, rubric v2.5): each category is mostly specific
    with at least one general word; order isn't graded, since buyers see one flat
    list. Synonyms fail only in mood (calm and serene); colors overlap freely;
    spoonflower_style is exempt from the about-5 count. In the tagger since `tagger_a_v4`.
  - Shared words between tags (2026-12-15, rubric v2.2): two tags may share a word
    when both are real search terms naming different things (powder room, living
    room); a tag that is just another tag plus a word fails (geometric shapes and
    geometric). Decided from the baseline labels. In the tagger since `tagger_a_v4`.
  - Tag categories aren't graded (2026-12-15): D2 grades only the audience and
    Spoonflower style, not which category a tag sits in. Even the author mixes
    categories, and Spoonflower shows one flat list of tags; the categories stay
    in the schema and prompt to make listings cover different angles.
  - How gold is used (2026-12-14): in the benchmark run, each tagger listing is
    compared with the author's gold listing for the same design. A gold word
    counts as found if it is anywhere in the tagger's listing, title or tags,
    because a title word can't be used again as a tag, so the title decides
    what the tags can hold. Gold titles are written for that reason. Reported:
    the share of gold tags found per category, and the share of all gold words
    (title and tags) found overall. Matching is on exact words or plurals.
    This shows what the tagger misses on real designs, which the rubric can't.
    Gold holds the author's first-thought words (usually 1 to 3 per category),
    not a complete list, so the number reads as "the tagger found X% of the
    words a seller thinks of first"; extra tags are never counted against it.
    So gold doesn't follow the rubric (2026-12-18): a category may be empty and a
    title word may repeat as a tag. The same word in the title and a tag counts once
    in the overall share.
  - Gold listings have no description (2026-12-14): D6 grades a description
    against its rule, not against an answer, so the tagger still writes one.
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
- **Bad tags per listing** (2026-12-15) is a third separate metric: the number of
  tags that fail D1 (untrue, or not a word a buyer would search). One weak tag
  out of about 40 fails D1, so the pass rate alone hides a listing that went from
  3 bad tags to 1. The judge lists its D1 bad tags, not just pass/fail; the human
  bad tags are the listing's tags named in the D1 reason. Baseline (human, 30
  listings): 60 of 1,174 tags, median 2 per listing;
  74 after the Phase A review so far (2026-12-18, mostly allover).
- **Baseline is version A** (2026-12-12): the tagger gets no vocabulary. Giving it
  `final_vocabulary.csv` (version B) is a later Phase B iteration.
- **Audience** (2026-12-12, changed in the pilot 2026-12-13): every listing picks
  one audience, interiors or makers. Event buyers are reached through occasion
  words in the use tags.
- **Intended audience and style** are recorded for every design: saved with each
  synthetic image when it is generated, and noted by the author for each real
  design. Neither is graded against the intended one: D2 grades spoonflower_style
  by whether it fits what's drawn (rubric v2.3, 2026-12-16: a design made as
  maximal can rightly come out earthy), and the audience by fit too (pilot, 2026-12-13): either can be right
  if the design suits it and the listing is built for it (D2 and D4). The intended
  audience stays a segment in the analysis.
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

See [rubric.md](../shared/rubric.md): D1 true and useful words, D2 right classification,
D3 specific and general, D4 consistency, D5 title, D6 description, D7 IP safety.
Format (title ≤ 66 characters, description ≤ 150, 1 to 10 tags per category;
in a plain solid, empty subject, theme and technique) is
checked by code in `schema.py`, not graded.

## Steps

**Before building**
1. Finish the Unit 8 exercises (required before MP1).
2. Build the vocabulary in `data/vocabulary/`. Done.
3. Define the schema. Done (`schema.py`).
4. Write the rubric. Done ([rubric.md](../shared/rubric.md)).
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
   from the tagger.
7. Pilot on 5 designs: generate them with the chosen model, run the tagger, and
   label the 5 listings with the rubric. Accepted pilot images join the
   synthetic set (`data/synthetic/images/`) as their grid slots. The 5 cover the hard cases: a motif
   design, an abstract design, a plain texture, a plain solid and a holiday
   design. Fix whatever the pilot shows (image
   prompts, rubric wording, tagger prompt), then freeze the rubric.
   Pilot 1 (`tagger_a_v1`, rubric v1, labels in `data/labels/pilot_human.json`):
   1 of 5 passed. Fixes, now in `tagger_a_v2`, the schema, README and rubric v2:
   one audience per listing; fill each category up to 5 tags, graded in D3;
   style tags only for a look the design clearly shows, else a general word;
   texture designs get a faux technique, never flat; a use word in the title
   only on a really clear fit; a plain solid's title is Plain Solid plus its
   color (it may repeat solid and its broad color in the tags).
   Pilot 2 (`tagger_a_v2`, labels in `data/labels/pilot2_human.json`): 1 of 5
   passed, 6 failed rules (down from 10), mostly odd or untrue words (D1).
   Rubric changes from it: audience graded by fit, not the intended audience
   (D2); odd and weak words are D1; D3 checks specific-to-general order; plain
   and textured solids get several shade names in the title; a textured solid
   is treated like a plain solid, with up to 10 technique tags for the texture
   and a theme when the texture evokes one.
   Pilot 3 (labels in `data/labels/pilot3_human.json`): 2 of 5 passed, 3 failed
   rules (10, then 6, then 3), each a single odd word under D1 (canyon, animal
   repeat, primitive, gingham, plaid). No rubric change was needed. Rubric v2 frozen (2026-12-13).
8. Generate the 60 synthetic images from the grid and save them, each with its
   pattern type, intended style, audience and kind. Done (2026-12-13).
   Runs use `data/synthetic/images_294/` (2026-12-14), built by
   `python -m pattern_tagger.thumbnails`: the benchmark's real designs exist only
   as Spoonflower's 294 x 294 px thumbnails, which show a crop at print scale, so
   each tile is cropped (75% of its width for small, 60% medium, 50% large;
   40% for textures, whose texture is the feature; the whole tile for plain
   solids) and shrunk to 294 px, so the defining features (an ikat's feathered
   edges, a weave or brushwork) stay visible.
   The pilots ran on the full 1024 px tiles.
9. Run the pipeline:
   1. generate listings
   2. gate: code pre-checks, logged and shown as flags while labeling, not used to
      skip listings (2026-12-15: the baseline gate failed 53 of 60, mostly the D1
      subject check, partly on harmless synonyms)
   3. label 30, spread across the grid: 5 per style, mixing pattern type,
      audience and kind
   4. judge: pass/fail and a reason per dimension, plus the list of D1 bad tags
   5. analysis: agreement per dimension, and bad tags per listing (judge vs human)
   6. Phase A: review the judge's disagreements, write the decisions into the
      rubric (as amendments) and the judge prompt, rerun until agreement is
      80% or more on every dimension. Then two checks, both labeled by the human
      without seeing the judge: about 6 seeded broken listings (two each breaking
      D2, D4 and D7, which almost never fail in the 30), to show the judge
      catches those fails; and about 10 fresh listings from the unlabeled 30, to
      show agreement holds beyond the listings it was tuned on.
      Done 2026-12-18: judge_v5 kept, rubric frozen at v2.7; results in
      docs/iteration_log.md ("Phase A check").
   7. Phase B. The official score is `python -m pattern_tagger.score`: the judge's grades, with
      vector and flat allowed in every version (2026-12-19; monoline is banned again). Since 2026-12-18 also a second look (`python -m pattern_tagger.review`):
      the tagger's model checks every tag against the image again and removes the ones
      that don't fit. Since `reviewer_v3` any word it puts in must be on the approved list
      (`final_vocabulary.csv`; subjects are free). It can swap a tag,
      fill a list left short, and change one word of a title. Since `reviewer_v4` a list
      that ends under 3 tags goes back to the model once (`fill_v1`). Since `reviewer_v5`
      it checks every title word too. `reviewer_v6` also completes the subject
      list (about 5, mostly specific), and the whole color story, not just the background,
      decides audience and mood (`tagger_a_v9` too; the human's rule). `tagger_a_v9` also
      describes the most obvious, undeniable things first in the summary and keeps them all in
      the title or tags (the human's idea). `reviewer_v6` adds obvious words the listing still lacks. `reviewer_v7`
      removes only with proof and adds only obvious words. Next, not run: the second look also
      brings short lists to 3 itself, so there is no refill step, and the run records which lists stay short. A prompt gets its version
      number only when it runs; until then it is called next or draft. Never the judge's model, so the judge still
      grades work it had no part in.
   8. benchmark run: rubric grades plus the gold comparison (see Decisions;
      `python -m pattern_tagger.gold`, built 2026-12-19)

## Open

- Search for a public benchmark and record the result in the README.
- Get the options in Spoonflower's three upload dropdowns (Styles, Patterns &
  Techniques, Seasons, Holidays & Occasions) for version B and for taxonomy
  coverage. Version A's prompt doesn't use them (only spoonflower_style and the
  broad colors).
- How to collect suggested keywords: manually, with Claude in Chrome, or via
  the extension.

## Limitations

- **Pattern types (decided 2026-12-14: keep 5 for the course run).** The
  benchmark and synthetic set cover only florals, geometric, kids/novelty,
  holiday and textures. The tagger accepts any image, but nothing measures it
  on other types: ornamental (damask, paisley), scenic and murals, painterly
  abstracts, animal skins, text designs, or panels and placement prints. The
  prompt is tuned only on the 5. For production: sort the real library into
  these types plus "doesn't fit", and add a separately reported slice for any
  type the shop makes often.
- **Image size.** The real designs exist only as Spoonflower's 294 x 294 px
  JPEG thumbnails, so the benchmark runs at that size and the synthetic set is
  cropped and shrunk to match (see step 8). The crop shares were set by eye, not
  measured, and the synthetic thumbnails are PNG, without JPEG artifacts. Fine
  detail (small text, a fine weave) is harder to see than in a full-size upload.
- **Benchmark coverage.** One design per family, 10 per pattern type, from one
  shop. Gaps: no Easter, New Year or Lunar New Year design whose holiday shows
  in the image; Halloween is a single design cued only by color (orange and
  brown houndstooth); one text design (a Cyrillic alphabet); 3 of the 4 IP tests
  reference the same pop star.
