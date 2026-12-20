# pattern-tagger

Turns a surface-pattern design image into a Spoonflower listing: a title and
1 to 10 tags per category, about 5 usually (subject, theme, style, mood…), most relevant first,
mixing SEO terms with interior-design vocabulary. An LLM judge,
calibrated against human labels, scores each listing, and prompt corrections
then cut the failures. A second look (`review.py`) then has the tagger's model check
every tag against the image, take out what doesn't fit and refill short lists, only
with words from an approved list. On real designs, `gold.py` counts how many of the
author's own first-thought words the tagger finds.

Mini-Project 1 of the newline AI Accelerator (2026): the original brief
(synthetic DIY repair Q&A + LLM judge) applied to Spoonflower listings.

| Original brief | This project |
|---|---|
| Synthetic DIY repair Q&A | Synthetic pattern images → generated listings |
| 7 Q&A fields | 7 listing fields |
| 5 repair categories (20% each) | 5 pattern types (20% each) |
| 6 quality dimensions | 7 listing dimensions |
| Public benchmark dataset | ~50 of the author's real designs + gold tags |

## Listing fields

Defined in `src/pattern_tagger/schema.py`.

| Field | Purpose |
|---|---|
| `audience` | Who mainly buys it, exactly one, the best fit: interiors (wallpaper, murals) or makers (fabric). Event buyers are reached through occasion words in the use tags (wedding, party). Picked before the title and tags, and steers them |
| `title` | Spoonflower title, 3 to 66 characters, no punctuation except an apostrophe or hyphen inside a word, multi-word terms with spaces (Mid Century Modern): ideally the most specific true word from each tag category, most relevant first, no filler words (in, with, and) except inside a term that needs one (Arts and Crafts). A broad word (Floral, Geometric) only when no more specific searched word is equally true. It names the main subject, or two when two are clearly the main ones, or the theme when there are more or none stands out. A color only when it defines the design, in the buyer's word for it (Blush), placed last. A use word (Nursery) only when the fit is really clear; Accent Wall only on a statement design. A plain solid's title says what it is: Plain Solid, then several shade names for its color (Plain Solid Sage Green Eucalyptus Celadon). A textured solid names the texture, then several shade names (Faux Linen Texture Olive Moss Khaki). Title words aren't repeated in the tags, except that a plain or textured solid may repeat solid, its texture and its broad color, and a broad color named in the title may also be the broad color tag |
| `description` | Spoonflower description for buyers: 1 or 2 sentences, at most 150 characters, that help buyers picture using the design, in words the title and tags don't already use |
| `tags` | 1 to 10 tags in each of 9 categories (about 5 usually), see [Tag categories](#tag-categories) |
| `design_summary` | What's visibly in the design, the most obvious things first: every drawn thing and what it is doing, any lettering, colors, look and layout. Written first, then the audience; its most prominent things must all be in the title or a tag. The judge reads it too |
| `tag_rationale` | Each tag and one line on why it fits (for the judge, and for reading later) |
| `ip_risk` | Risky terms, or "none" plus a reason |

### Tag categories

Every category except pattern and technique aims for about 5 tags, most relevant first: about 5 whenever that many true, useful ones exist, up to 10 only when the extra ones are just as relevant, never padded with weak words (crafts). Pattern and technique get 3 to 5, each one clearly visible in the design. The exceptions are a **plain solid** (one color, nothing drawn): pattern says `solid`, subject, theme and technique stay empty, and color gets up to 10 tags, since the color is the design; and a **textured solid** (one color with only a texture, like faux linen): treated the same, with pattern `textured solid`, except that theme is still used when the texture evokes one (grasscloth, coastal), and technique also gets up to 10 tags to describe the texture.

| Category | What it holds | Examples |
|---|---|---|
| `subject` | What is actually drawn, or what it is doing. Only things visible in the image. In abstract designs, the shapes or marks, as buyers search them | fox, lemon, mushroom, sleeping; arches, waves, brushstrokes |
| `spoonflower_style` | One or more of Spoonflower's six broad styles (fixed list) | minimal, classic, whimsical, maximal, modern, earthy |
| `theme` | The world the design belongs to or evokes. In abstract designs, what it reminds you of | woodland, nautical, space; desert (terracotta arches), coastal (blue waves) |
| `style` | The interior, decor or trend look the design suits, only a look it clearly shows; when unsure, a general word (retro, traditional) over a niche one | grandmillennial, japandi, art deco, cottagecore |
| `pattern` | Pattern type and layout. Add a scale tag only when the scale is unusually small or large | floral, damask, gingham, toile de jouy, solid, textured solid; micro mini, oversized |
| `mood` | The feeling it gives, each tag a different feeling | romantic, nostalgic, playful, warm |
| `color` | Designer color names, then tone and undertone, plus at least one of Spoonflower's 11 broad colors (blue, green, pink, black, yellow, white, brown, purple, red, grey, orange) | sage, terracotta, dusty rose; warm, muted; green |
| `technique` | How the artwork looks made. Material looks get "faux", since the fabric is printed; a texture design gets a faux tag (faux linen, faux texture); never how the file was made (digital), except vector on crisp, evenly colored shapes; a textured solid gets up to 10 that describe the texture | watercolor, linocut, hand-drawn, faux linen |
| `use` | Room, project, season, occasion, or who it is for, read from what the other tags have in common (neon summer roses: swimwear). Blender for a basic print makers use to coordinate | nursery, quilt, christmas, wedding, baby girl, blender |

Rules across all categories:
- **Specific and general:** with 2 or more tags, a category is mostly specific words with at least one general word (grandmillennial, english cottage, traditional). A plain word that clearly fits is never left out for a specific one. The order doesn't matter.
- **No repeats:** no title word is used again in a tag, counting plurals and other forms, and no tag is just another tag with a word added (geometric shapes and geometric). Two tags may share a word when both are real searches for different things (powder room and living room). Colors may overlap (jade green and green), and a plain or textured solid may repeat solid and its texture.
- **Different moods:** no two mood tags that a buyer would be just as happy with (calm and serene). Overlapping words are fine in other categories.
- **Only searched words:** nothing about how the file was made (digital illustration; vector is allowed), no drawing terms (hard edge), and no words that say too little (allover, directional, footwear). Accent wall only on a statement design.
- **No product words:** fabric, wallpaper, print, pattern, design, textile. Terms like leopard print are fine.
- **Spelling:** multi-word tags use spaces (art nouveau), only normally hyphenated words keep a hyphen (hand-drawn). Spoonflower's spelling (grey), and otherwise the words American buyers use, written out (houndstooth, not puppytooth; christmas, not xmas).

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env   # then add API keys
```

## Two tries

The prompt work is split into two separate experiments. Both start from the same baseline,
`tagger_a_v3`, and are graded by the same judge on the same designs.

| | Where | What it is |
|---|---|---|
| **First try** | `src/pattern_tagger/`, `data/runs/`, `data/runs_real_designs/`, `docs/iteration_log.md` | `tagger_a_v3` to `v10`, with the second look and refill. Kept as the reference |
| **Second try** | `second_try/`, everything in one folder | Starts again from `tagger_a_v3`, with its own prompts, code, runs and log |
| **Shared, frozen** | `judge.py`, `judge_v5`, `docs/rubric.md`, `data/synthetic/` | What both are measured with |

## Layout

```
data/vocabulary/     tagging vocabulary
data/synthetic/      images/<pattern type>/: the synthetic set, each image with a .json
                     (prompt, model, pattern type, intended style, audience, kind,
                     typicality); attempts.jsonl logs every generation with its accept
                     or reject reason; model_tests/ holds comparisons (previews/, the
                     2 x 2 repeat views, stays local)
data/benchmark/      real designs (images git-ignored) + gold tags
data/labels/         human pass/fail labels
data/runs/           listings and judge scores, one folder per run
data/runs_real_designs/  first try: its runs on real designs, anonymized
outputs/             charts
src/pattern_tagger/  one module per pipeline step
docs/plan.md         decisions and step order
docs/rubric.md       the seven pass/fail dimensions
docs/iteration_log.md  the first try: one entry per prompt change, with before/after numbers
second_try/          the second try: its prompts, code, runs and log
```
