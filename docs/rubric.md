# Rubric (v1)

Six pass/fail dimensions, graded the same way by you and the LLM judge. A listing
passes overall only if all six pass. Unsure? Decide anyway, write why, mark it a
close call.

Code already checks the format (tag counts, fixed word lists, title length and
punctuation), so the rubric grades only quality.

| | Dimension | Pass if… | Fails, for example | Not this rule |
|---|---|---|---|---|
| D1 | Visual accuracy | the summary and every tag are true of the image | a motif that isn't drawn; a color that isn't there; watercolor on flat shapes | right word, wrong place (D2) |
| D2 | Right classification | audience, spoonflower_style and every tag are in the right box | makers for a large mural; woodland under style | is it true (D1); choices that contradict (D4) |
| D3 | Specific and general mix, no wasted tags | every category with 2+ tags leads with its most specific true word and also has a general one; every tag reaches a different search | floral first on a clear chintz; only niche words with no general one; "beautiful" anywhere; fox and foxes; a product word (fabric, wallpaper); fox, fox-print and woodland-fox together | a wrong word (D1) |
| D4 | Consistency | all the choices tell one story: audience, spoonflower_style, style, mood, use and color agree with each other and the design | minimal style with maximalist tags; interiors audience but use leads with quilt; moody mood with pastel colors | a single wrong box (D2) |
| D5 | Title | it names the main subject, leads with the strongest terms, colors last, no filler | subject missing; "in" or "with"; a color first | length and punctuation (code) |
| D6 | Description and IP | natural sentences using synonyms; no brand, character or artist names anywhere | a keyword list; william-morris or disney | wrong tags (D1–D4) |

## Where each field is graded

- design_summary: D1
- audience, spoonflower_style: D2
- tags: D1, D2, D3
- how audience, spoonflower_style and the tags fit together: D4
- title: D5
- description, brand names: D6
- tag_rationale, ip_risk: not graded, they explain failures

## Code pre-checks (Step 2 gate)

These are cheap filters run before labeling. A listing that fails one is logged and skipped.

| | Pre-check |
|---|---|
| D1 | summary has at least 60 characters |
| D2 | no tag is filed under a different category than final_vocabulary.csv gives it |
| D3 | no vague praise (beautiful, unique, stunning, nice, lovely); no product-word tags (fabric, wallpaper, print, pattern, design, textile, or a tag ending in one, unless the term is in final_vocabulary.csv, like leopard-print); no singular and plural pair (fox, foxes); no word used in 3 or more tags |
| D4 | spoonflower_style doesn't hold both minimal and maximal |
| D5 | the title contains a subject tag |
| D6 | no brand or artist names from a block-list |
