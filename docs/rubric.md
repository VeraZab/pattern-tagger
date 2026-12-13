# Rubric (v1)

Seven pass/fail dimensions, graded the same way by you and the LLM judge. A listing
passes overall only if all seven pass. Unsure? Decide anyway, write why, mark it a
close call.

The rubric never changes between tagger versions; only the tagger's prompt does,
so every version is measured the same way. Whether tags are Spoonflower's own terms
is not graded here; it is reported separately as taxonomy coverage, and so is
the number of tags per listing.

Code already checks the format (tag counts, fixed word lists, title length and
punctuation, description length), so the rubric grades only quality.

| | Dimension | Pass if… | Fails, for example | Not this rule |
|---|---|---|---|---|
| D1 | Visual accuracy | the summary and every tag are true of the image | a motif that isn't drawn; a color that isn't there; watercolor on flat shapes | right word, wrong place (D2) |
| D2 | Right classification | the audience matches the design's intended audience, spoonflower_style includes its intended style, and every tag is in the right box | makers when the design was made for interiors; whimsical missing on a design made as whimsical; woodland under style | is it true (D1); choices that contradict (D4) |
| D3 | Specific and general mix, no wasted tags | each category's tags lead with its most specific true word that isn't already in the title, and every category with 2+ tags also has a general one; every word is used once across the title and tags | floral leading the pattern tags on a clear chintz when chintz isn't in the title; only niche words with no general one; "beautiful" anywhere; a title word repeated in a tag (fox in the title, fox print as a tag); two tags sharing a word (ticking stripe, vertical stripe); a plural or synonym of a word already used (foxes; calm and serene); a product word (fabric, wallpaper) | a wrong word (D1) |
| D4 | Consistency | all the choices tell one story: audience, spoonflower_style, style, mood, use and color agree with each other and the design | minimal style with maximalist tags; interiors audience but use leads with quilt; moody mood with pastel colors | a single wrong box (D2) |
| D5 | Title | it holds the most specific true word from each category (as many as fit), names the main subject (a plain solid has none), most relevant first, no filler; a color only when it defines the design, then last (first in a plain solid) | a general word where a specific one fits (Floral on a clear chintz); subject missing; "in" or "with"; a color that doesn't define the design; a color before other words | length and punctuation (code) |
| D6 | Description | 1–2 natural sentences that help buyers picture using the design, true to it, in words the title and tags don't use | a keyword list; mostly the tag words again; describes something not in the design | wrong tags (D1–D4); brand names (D7) |
| D7 | IP safety | nothing in the listing names a trademark, brand, character or artist, or claims the design is by someone else | william morris or disney as a tag; "Liberty style" in the description | anything else wrong with the description (D6) |

The right box for each tag (D2) is defined in the README's [Tag categories](../README.md#tag-categories)
table, including how abstract designs fill subject and theme.

`tag_rationale` and `ip_risk` aren't graded. They're the model's own notes, used only to
explain why a listing failed.

## Code pre-checks (Step 2 gate)

These are cheap filters run before labeling. A listing that fails one is logged and skipped.

| | Pre-check |
|---|---|
| D1 | every subject tag, or its plural, appears in design_summary (a tag the summary never mentions is likely not drawn) |
| D2 | no tag is filed under a different category than final_vocabulary.csv gives it |
| D3 | no vague praise (beautiful, unique, stunning, nice, lovely); no product-word tags (fabric, wallpaper, print, pattern, design, textile, or a tag ending in one, unless the term is in final_vocabulary.csv, like leopard print); no word, or its plural, used twice across the title and tags |
| D4 | spoonflower_style doesn't hold both minimal and maximal |
| D5 | no filler words (in, with, and, the, for) as separate words in the title |
| D6 | fewer than half of the description's words are title or tag words |
| D7 | no brand or artist names from a block-list, in any field |
