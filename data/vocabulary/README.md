# Vocabulary

`final_vocabulary.csv`: 928 terms (882 active), built from Spoonflower's taxonomy, the
author's own working vocabulary and our research, and approved word by word (2026-12-19).
The baseline tagger (version A) doesn't see it. It is used to measure the tags, and the
second look (`first_try/step1_generate/review.py`) may only put in active words from it, each in
its own category. Giving it to the tagger is a later iteration (version B).

A term can have two rows when it belongs to two categories: seasons and holidays (`use`
and `theme`), `botanical`, `warm`, `bold`, `color block`, `mosaic` and `graphic`.

| Column | Values |
|---|---|
| `term` | The term, lowercase. Multi-word terms are written with spaces, as buyers search them (`art nouveau`, `dusty rose`); Spoonflower search treats hyphenated and spaced forms differently. Only words that normally have a hyphen keep it (`hand-drawn`, `wabi-sabi`). Material and handmade words carry `faux` (`faux linen`, `faux embroidery`), because the fabric is printed |
| `category` | `spoonflower_style` (Spoonflower's six broad styles: minimal, classic, whimsical, maximal, modern, earthy; every design gets at least one), `theme` (the world the design belongs to or evokes: woodland, nautical, celestial), `style` (an interior, decor or trend look: boho, art deco, cottagecore, japandi), `use`, `mood`, `pattern`, `color`, `technique` |
| `source` | `spoonflower` (243 terms that are Spoonflower's own) or `other` (685) |
| `skipped` | `true` for terms the tagger must not use, otherwise `false`. Skipped: synonyms of a kept term (`calming`, `serene` → `calm`; `autumn` → `fall`; the shortest word is kept, or Spoonflower's own word when there is one, except that a style is always kept under its full name: `toile` → `toile de jouy`, `mid-century` → `mid century modern`; a few synonyms the author wanted are active, like `serene`); words too vague to help (`home`, `projects`, `families`); and `william morris`, which implies the design is his or a Morris & Co. product |

## How it is used

- **Tagging (version B only):** tags come from this list. The design's motif
  (fox, mushroom…) is not in the list: the tagger names it freely from the image
  as a `subject` tag.
- **Taxonomy coverage:** the share of tags with `source = spoonflower`, reported
  next to the rubric, because Spoonflower's shop filters only find designs whose
  tags use its terms.
- **Categories:** each term's category is a guide for writing listings; which
  category a tag sits in isn't graded or checked (2026-12-15).
- **Pre-checks:** the `print`
  terms (leopard print, block print) are the allowed exceptions to the no-product-word rule.
- **Spelling:** Spoonflower's spelling wins, so a synonym maps to the
  Spoonflower term instead of getting its own entry.
