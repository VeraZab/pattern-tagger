# Rubric (v1)

Six pass/fail dimensions, graded the same way by you and the LLM judge. A listing
passes overall only if all six pass. Unsure? Decide anyway, write why, mark it a
close call.

The rubric is the same for every tagger version, so a version can fail a rule its
prompt doesn't mention yet (version A isn't given Spoonflower's terms, which D3 asks for).

Code already checks the format (tag counts, fixed word lists, title length and
punctuation, description length), so the rubric grades only quality.

| | Dimension | Pass if… | Fails, for example | Not this rule |
|---|---|---|---|---|
| D1 | Visual accuracy | the summary and every tag are true of the image | a motif that isn't drawn; a color that isn't there; watercolor on flat shapes | right word, wrong place (D2) |
| D2 | Right classification | the audience matches the design's intended audience, and spoonflower_style and every tag are in the right box | makers when the design was made for interiors; woodland under style | is it true (D1); choices that contradict (D4) |
| D3 | Best words, specific and general mix, no wasted tags | each category's tags lead with its most specific true word that isn't already in the title, and every category with 2+ tags also has a general one; general words are Spoonflower's own terms where one fits, and specific words are established decor or trend terms; every word is used once across the title and tags | floral leading the pattern tags on a clear chintz when chintz isn't in the title; flowery instead of floral, xmas instead of christmas; an invented term (granny modern chic) instead of an established one (grandmillennial); only niche words with no general one; "beautiful" anywhere; a title word repeated in a tag (fox in the title, fox print as a tag); a plural or synonym of a word already used (foxes; calm and serene); a product word (fabric, wallpaper) | a wrong word (D1) |
| D4 | Consistency | all the choices tell one story: audience, spoonflower_style, style, mood, use and color agree with each other and the design | minimal style with maximalist tags; interiors audience but use leads with quilt; moody mood with pastel colors | a single wrong box (D2) |
| D5 | Title | it holds the most specific true word from each category (as many as fit), names the main subject, most relevant first, no filler; a color only when it defines the design, then last | a general word where a specific one fits (Floral on a clear chintz); subject missing; "in" or "with"; a color that doesn't define the design; a color before other words | length and punctuation (code) |
| D6 | Description and IP | 1–2 natural sentences that help buyers picture using it, in words the title and tags don't use; no brand, character or artist names anywhere | a keyword list; william morris or disney | wrong tags (D1–D4) |

## Where each field is graded

- design_summary: D1
- audience: D2, against the intended audience saved with each design
- spoonflower_style: D2
- tags: D1, D2, D3
- how audience, spoonflower_style and the tags fit together: D4
- title: D5
- description, brand names: D6
- tag_rationale, ip_risk: not graded, they explain failures

## Code pre-checks (Step 2 gate)

These are cheap filters run before labeling. A listing that fails one is logged and skipped.

| | Pre-check |
|---|---|
| D1 | every subject tag, or its plural, appears in design_summary (a tag the summary never mentions is likely not drawn) |
| D2 | no tag is filed under a different category than final_vocabulary.csv gives it |
| D3 | no vague praise (beautiful, unique, stunning, nice, lovely); no product-word tags (fabric, wallpaper, print, pattern, design, textile, or a tag ending in one, unless the term is in final_vocabulary.csv, like leopard print); no word, or its plural, used twice across the title and tags |
| D4 | spoonflower_style doesn't hold both minimal and maximal |
| D5 | no filler words (in, with, and, the, for) as separate words in the title |
| D6 | no brand or artist names from a block-list |
