# pattern-tagger

Turns a surface-pattern design image into a Spoonflower listing: a title and
1 to 5 tags per category (subject, theme, style, mood…), most relevant first,
mixing SEO terms with interior-design vocabulary. An LLM judge,
calibrated against human labels, scores each listing, and a prompt correction
then cuts the failures.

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
| `audience` | Who mainly buys it, at least one, best fit first: interiors (wallpaper, murals) or makers (fabric). Event buyers are reached through occasion words in the use tags (wedding, party). Picked before the title and tags, and steers them |
| `title` | Spoonflower title, 3 to 66 characters, no punctuation, multi-word terms with spaces (Mid Century Modern): ideally the most specific true word from each tag category, most relevant first, no filler words (in, with, and). A color only when it defines the design, in the buyer's word for it (Blush), placed last. Title words aren't repeated in the tags |
| `description` | Spoonflower description for buyers: 1 or 2 sentences, at most 150 characters, that help buyers picture using the design, in words the title and tags don't already use |
| `tags` | 1 to 5 tags in each of 9 categories, see [Tag categories](#tag-categories) |
| `design_summary` | What's visibly in the design: every drawn thing and what it is doing (for the judge) |
| `tag_rationale` | Each tag and one line on why it fits (for the judge, and for reading later) |
| `ip_risk` | Risky terms, or "none" plus a reason |

### Tag categories

Every category gets 1 to 5 tags, most relevant first. The one exception is a **plain solid** (one color, nothing drawn): pattern says `solid`, subject, theme and technique stay empty, and color gets up to 10 tags, since the color is the design.

| Category | What it holds | Examples |
|---|---|---|
| `subject` | What is actually drawn, or what it is doing. Only things visible in the image. In abstract designs, the shapes or marks, as buyers search them | fox, lemon, mushroom, sleeping; arches, waves, brushstrokes |
| `spoonflower_style` | One or more of Spoonflower's six broad styles (fixed list) | minimal, classic, whimsical, maximal, modern, earthy |
| `theme` | The world the design belongs to or evokes. In abstract designs, what it reminds you of | woodland, nautical, space; desert (terracotta arches), coastal (blue waves) |
| `style` | The interior, decor or trend look the design suits | grandmillennial, japandi, art deco, cottagecore |
| `pattern` | Pattern type and layout. Add a scale tag only when the scale is unusually small or large | floral, damask, gingham, toile de jouy, solid; micro mini, oversized |
| `mood` | The feeling it gives, specific before general | romantic, nostalgic, playful; cute, pretty |
| `color` | Designer color names, then tone and undertone, plus at least one of Spoonflower's 11 broad colors (blue, green, pink, black, yellow, white, brown, purple, red, grey, orange) | sage, terracotta, dusty rose; warm, muted; green |
| `technique` | How the artwork looks made. Material looks get "faux", since the fabric is printed | watercolor, linocut, hand-drawn, faux linen |
| `use` | Room, project, season, occasion, or who it is for. Blender for a basic print makers use to coordinate | nursery, quilt, christmas, wedding, baby girl, blender |

Rules across all categories:
- **Specific and general:** with 2 or more tags, a category mixes specific and general words, specific first (grandmillennial, english cottage, traditional).
- **No word twice:** each word is used once across the title and all tags, counting plurals and other forms. Tags that would share a word merge into one (ticking vertical stripe, not ticking stripe and vertical stripe). No tag that is only a synonym or spelling variant of another (calm and serene), no word in two categories.
- **No product words:** fabric, wallpaper, print, pattern, design, textile. Terms like leopard print are fine.
- **Spelling:** multi-word tags use spaces (art nouveau), only normally hyphenated words keep a hyphen (hand-drawn). Spoonflower's spelling (grey).

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env   # then add API keys
```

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
outputs/             charts
src/pattern_tagger/  one module per pipeline step
docs/plan.md         decisions and step order
docs/rubric.md       the seven pass/fail dimensions
docs/iteration_log.md  one entry per prompt change, with before/after numbers
```
