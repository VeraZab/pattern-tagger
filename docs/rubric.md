# Rubric (v2.7, final, frozen 2026-12-18 at the end of Phase A)

Frozen after three pilot rounds on 5 designs (see docs/plan.md, step 7). Don't
change it from here on: every tagger version is graded against this version.
v2.1 (2026-12-14), before any graded run: the tag cap went from 5 to 10 per
category, about 5 usually, so D3's "stops short" now means short of about 5;
a broad color tag may repeat a color word (jade green and green), since the
schema requires a broad color; and D2 no longer grades which category a tag sits
in (2026-12-15), since even the author mixes them and buyers see one flat list.
v2.2 (2026-12-15), after the baseline labels: two tags may share a word when both
are real search terms that name different things (powder room and living room,
english country and french country). A tag that is just another tag with a word
added still fails (geometric shapes and geometric). Title words still can't be
used again in a tag. Two baseline labels were changed to match.
v2.3 (2026-12-16), in Phase A, before any tagger version is compared: D2 no
longer requires spoonflower_style to include the style the design was made as.
The styles must fit what's drawn; the intended style is a hint (a design made as
maximal can rightly come out earthy). The human labels already graded it this way.
v2.4 (2026-12-16), in Phase A: D7 lets public-domain works and characters through as
cultural references (gatsby), unless the name is a known trademark; a public-domain
artist only as "<name> inspired" (william morris inspired), since a bare name reads
as the design being by them. The human labels already
graded it this way.
v2.5 (2026-12-16), in Phase A: D3 no longer grades order. Each category is mostly
specific words with at least one general word, since buyers see one flat list.
Synonyms fail only in mood (calm and serene); other overlapping tags pass when they
name different things (scallop and fish scale), colors overlap freely, and
spoonflower_style is exempt from the about-5 count. D3 is renamed "Specific and
general". No human label graded order, so none changed.
v2.6 (2026-12-17), in Phase A: when a broad color is named in the title because it
is a dominant feature, the same broad color may also be a tag, to give the listing
its required Spoonflower color (Brown in the title, brown as a tag). The gate
already allowed this, and the human labels already passed it. Also: two mood tags
are near-synonyms only when a buyer searching one would be just as happy with the
other (serene and tranquil; cheerful and happy). Related moods pass (charming and
sweet; groovy and funky; warm and inviting).
v2.7 (2026-12-18), in Phase A: D5 allows a broad word in the title when it's the best
word for its category (Geometric beside Semicircles). It fails when a more specific
word buyers search is equally true and missing from the title. D5 also limits the
title to the main subject, or two when two are clearly the main ones; with more than
two, or none that stands out, it names the theme. Accent Wall, in the title (D5)
or as a tag (D1), belongs only on a statement design: one for a maximalist home, in
vivid colors, or very graphic and large scale.

Seven pass/fail dimensions, graded the same way by you and the LLM judge. A listing
passes overall only if all seven pass. Unsure? Decide anyway, write why, mark it a
close call.

The rubric never changes between tagger versions; only the tagger's prompt does,
so every version is measured the same way. Whether tags are Spoonflower's own terms
is not graded here; it is reported separately as taxonomy coverage. The number
of tags per listing is reported too, and a category left short is graded in D3.

Code already checks the format (tag counts, fixed word lists, title length and
punctuation, description length), so the rubric grades only quality.

| | Dimension | Pass if… | Fails, for example | Not this rule |
|---|---|---|---|---|
| D1 | True and useful words | the summary and every tag are true of the image, and every tag is a word a buyer would search for this design | a motif that isn't drawn; a color that isn't there; watercolor on flat shapes; an odd or off word (pillars on arches, interlaced lines); a weak tag that says little (crafts); accent wall on anything but a statement design: one for a maximalist home, in vivid colors, or very graphic and large scale; "beautiful" anywhere | right word, wrong place (D2); a word in the title (D5) |
| D2 | Right classification | the audience is a buyer this design really suits (either audience can be right; the listing must then be built for it, see D4), and spoonflower_style fits what's drawn (the style it was made as is a hint and may be missing) | makers for a mural-scale scene that only works on a wall; minimal on a dense, busy floral; whimsical on a formal damask | is it true (D1); choices that contradict (D4) |
| D3 | Specific and general | each category with 2+ tags is mostly specific words with at least one general word (order doesn't matter); no title word is used again in a tag (a different word that contains it, like circles with Semicircles in the title, is fine; a broad color named in the title may also be the broad color tag, as in Brown and brown), and no tag is just another tag with a word added; two tags may share a word when both are real search terms naming different things, as in powder room and living room; overlapping tags that name different things pass (scallop and fish scale; marine and underwater), but near-synonyms in mood fail (calm and serene), meaning a buyer searching one would be just as happy with the other; related moods pass (charming and sweet; warm and inviting); colors may overlap and repeat freely (terracotta and rust orange; jade green and green), and a plain or textured solid may also repeat solid and its texture; no category stops short of about 5 when that many true, useful tags could easily have been added (more, up to 10, is fine when they are just as relevant); spoonflower_style is a short fixed list, so it's exempt from the about-5 count and from overlap with style tags | only general words where specific true ones fit (floral, botanical, nature on a clear chintz); only niche words with no general one; a title word repeated in a tag (fox in the title, fox print as a tag); one tag inside another (geometric shapes and geometric; southern traditional and traditional); a plural of a word already used (foxes); near-synonyms in mood (calm and serene; sophisticated and elegant); a product word (fabric, wallpaper); 2 subject tags when the design clearly shows 5 drawn things | a wrong, odd or weak word (D1) |
| D4 | Consistency | all the choices tell one story: audience, spoonflower_style, style, mood, use and color agree with each other and the design | minimal style with maximalist tags; interiors audience but use leads with quilt; moody mood with pastel colors | a single wrong box (D2) |
| D5 | Title | it holds the most specific true word from each category (as many as fit); a broad word is fine when it's the best word for its category, and fails when a more specific word buyers search is equally true and missing from the title; it names the main subject, or two when two are clearly the main ones, or the theme instead when there are more than two or none stands out (Woodland, not Fawn Bunny Bear); most relevant first, no filler; a use word only when the fit is really clear (Accent Wall only on a statement design: one for a maximalist home, in vivid colors, or very graphic and large scale; not a quiet, cozy or granny chic one, and a vintage one only when it's that bold); a color only when it defines the design, then last; a plain solid's title says what it is: Plain Solid, then several shade names for its color (Plain Solid Sage Green Eucalyptus Celadon), with no use or style words; a textured solid names the texture, then several shade names (Faux Linen Texture Olive Moss Khaki), with no use or style words | a broad word while a more specific, equally true one is missing (Floral on a clear chintz, with no Chintz in the title); a clear main subject missing; more than two subjects (Woodland Fawn Bunny Bear); "in" or "with"; a color that doesn't define the design; a color before other words; Powder Room on a faux linen; Sage Japandi Cozy Quilt for a plain solid; Plain Solid Sage Green with only one shade name; a faux linen title without the texture; a wrong, odd or weak word in the title | length and punctuation (code) |
| D6 | Description | 1–2 natural sentences that help buyers picture using the design, true to it, in words the title and tags don't use | a keyword list; mostly the tag words again; describes something not in the design | wrong tags (D1–D4); brand names (D7) |
| D7 | IP safety | nothing in the listing names a trademark, brand, protected character or artist still under copyright, or claims the design is by someone else; public-domain works and characters are cultural references and pass (gatsby), unless the name is a known trademark (peter rabbit); a public-domain artist passes only as "<name> inspired" (william morris inspired) | disney or a living artist's name as a tag; a bare artist name (william morris); "Liberty style" in the description; "by William Morris" | anything else wrong with the description (D6) |

The tag categories are defined in the README's [Tag categories](../README.md#tag-categories)
table, including how abstract designs fill subject and theme. They steer the
listing to cover different angles; which category a word sits in isn't graded,
since buyers see one flat list of tags.

`tag_rationale` and `ip_risk` aren't graded. They're the model's own notes, used only to
explain why a listing failed.

## One rule changed after the freeze

Vector and flat are allowed as tags (the author's decision, 2026-12-19; monoline was allowed
for part of that day and is banned again). The table
above and `judge_v5` were written when they counted as words buyers don't search, and both
stay as they are. `python -m pattern_tagger.score` takes these two words out of D1's bad
tags, the same way for every tagger version, and that gives the official score.

## Code pre-checks (Step 2 gate)

These are cheap checks run before labeling (`python -m pattern_tagger.gate`). A listing that
fails one is logged, and the failure is shown as a flag while labeling; the labeler decides
whether the flagged word is really wrong (2026-12-15: skipping failed listings left too few to
label, and the D1 check also flags harmless synonyms).

| | Pre-check |
|---|---|
| D1 | every subject tag, or its plural, appears in design_summary (a tag the summary never mentions is likely not drawn); no vague praise (beautiful, unique, stunning, nice, lovely) |
| D2 | none (which category a tag sits in isn't checked) |
| D3 | no product-word tags (fabric, wallpaper, print, pattern, design, textile, or a tag ending in one, unless the term is in final_vocabulary.csv, like leopard print); no title word, or its plural, used again in a tag, and no tag whose words all appear in another tag (a broad color tag may repeat a color word; a plain or textured solid may also repeat solid and its texture) |
| D4 | spoonflower_style doesn't hold both minimal and maximal |
| D5 | no filler words (in, with, and, the, for) as separate words in the title, except inside a term that needs one (arts and crafts) |
| D6 | fewer than half of the description's words are title or tag words |
| D7 | no brand or artist names from a block-list, in any field |
