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
| 5 repair categories | 5 pattern categories |
| 6 quality dimensions | 6 listing dimensions |
| Public benchmark dataset | ~50 of the author's real designs + gold tags |

## Listing fields

Defined in `src/pattern_tagger/schema.py`.

| Field | Purpose |
|---|---|
| `audience` | Who mainly buys it, at least one, best fit first: interiors (wallpaper, murals) or makers (fabric). Event buyers are reached through occasion words in the use tags (wedding, party). Picked before the title and tags, and steers them |
| `title` | Spoonflower title, 3 to 66 characters, no punctuation, multi-word terms with spaces (Mid Century Modern): ideally the most specific true word from each tag category, most relevant first, no filler words (in, with, and). A color only when it defines the design, in the buyer's word for it (Blush), placed last. Title words aren't repeated in the tags |
| `description` | Spoonflower description for buyers: 1 or 2 sentences, at most 150 characters, in words the title and tags don't already use |
| `tags` | 1 to 5 tags per category (every category needs at least one), most relevant first: subject (what is actually drawn), spoonflower_style (one or more of minimal, classic, whimsical, maximal, modern, earthy), theme, style, pattern (with a scale tag such as micro mini or oversized only when the scale is unusually small or large), mood, color (designer color names like sage or terracotta, tone and undertone like warm or muted, and at least one of Spoonflower's 11 broad colors: blue, green, pink, black, yellow, white, brown, purple, red, grey, orange), technique and use. With 2 or more tags, each category mixes specific and general words, specific first (grandmillennial, english cottage, traditional). No wasted tags: each word is used once across the title and tags (counting plurals and other forms), no synonym or spelling-variant tags, no product words (fabric, wallpaper). Spoonflower's spelling (grey) |
| `design_summary` | What's visibly in the design (for the judge) |
| `tag_rationale` | Each tag's kind and why (for the judge) |
| `ip_risk` | Risky terms, or "none" plus a reason |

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
data/synthetic/      generated images, prompts and categories
data/benchmark/      real designs (images git-ignored) + gold tags
data/labels/         human pass/fail labels
data/runs/           listings and judge scores, one folder per run
outputs/             charts
src/pattern_tagger/  one module per pipeline step
docs/plan.md         decisions and step order
docs/rubric.md       the six pass/fail dimensions
docs/iteration_log.md  one entry per prompt change, with before/after numbers
```
