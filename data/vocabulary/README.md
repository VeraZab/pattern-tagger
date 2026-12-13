# Vocabulary

`final_vocabulary.csv`: 556 terms (498 active), built from Spoonflower's taxonomy
and our own research. The baseline tagger (version A) doesn't see it; it is used to
measure the tags, and giving it to the tagger is a later iteration (version B).

| Column | Values |
|---|---|
| `term` | The term, lowercase. Multi-word terms are written with spaces, as buyers search them (`art nouveau`, `dusty rose`); Spoonflower search treats hyphenated and spaced forms differently. Only words that normally have a hyphen keep it (`hand-drawn`, `wabi-sabi`). Material and handmade words carry `faux` (`faux linen`, `faux embroidery`), because the fabric is printed |
| `category` | `spoonflower_style` (Spoonflower's six broad styles: minimal, classic, whimsical, maximal, modern, earthy; every design gets at least one), `theme` (the world the subjects belong to: woodland, nautical, celestial), `style` (an interior, decor or trend look: boho, art deco, cottagecore, japandi), `use`, `mood`, `pattern`, `color`, `technique` |
| `source` | `spoonflower` (214 terms that are Spoonflower's own) or `other` (342) |
| `skipped` | `true` for terms the tagger must not use, otherwise `false`. Skipped: synonyms of a kept term (`calming`, `serene` → `calm`; `autumn` → `fall`; the shortest word is kept, or Spoonflower's own word when there is one, except that a style is always kept under its full name: `toile` → `toile de jouy`, `mid-century` → `mid century modern`); words too vague to help (`home`, `projects`, `families`); and `william morris`, which implies the design is his or a Morris & Co. product |

## How it is used

- **Tagging (version B only):** tags come from this list. The design's motif
  (fox, mushroom…) is not in the list: the tagger names it freely from the image
  as a `subject` tag.
- **Grading D3:** you and the judge use it to check word choice: general words
  should be Spoonflower's own terms, specific words established decor terms.
- **Taxonomy coverage:** the share of tags with `source = spoonflower`, reported
  next to the rubric, because Spoonflower's shop filters only find designs whose
  tags use its terms.
- **Pre-checks:** the D2 gate check uses each term's category, and its `print`
  terms (leopard print, block print) are the allowed exceptions to the no-product-word rule.
- **Spelling:** Spoonflower's spelling wins, so a synonym maps to the
  Spoonflower term instead of getting its own entry.
