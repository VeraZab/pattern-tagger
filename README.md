# pattern-tagger

Turns a surface-pattern design image into a Spoonflower listing: a title and
13 tags that mix SEO terms with interior-design vocabulary. An LLM judge,
calibrated against human labels, scores each listing, and a prompt correction
then cuts the failures.

Mini-Project 1 of the newline AI Accelerator (2026): the original brief
(synthetic DIY repair Q&A + LLM judge) applied to Spoonflower listings.

| Original brief | This project |
|---|---|
| Synthetic DIY repair Q&A | Synthetic pattern images → generated listings |
| 7 Q&A fields | 5 listing fields |
| 5 repair categories | 5 pattern categories |
| 6 quality dimensions | 6 listing dimensions |
| Public benchmark dataset | ~50 of the author's real designs + gold tags |

## Listing fields

Defined in `src/pattern_tagger/schema.py`.

| Field | Purpose |
|---|---|
| `title` | Spoonflower title |
| `tags` | Exactly 13 tags, ≤ 20 characters each |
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
outputs/             charts and the iteration log
src/pattern_tagger/  one module per pipeline step
docs/plan.md         decisions and step order
```
