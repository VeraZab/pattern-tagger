# Vocabulary

`final_vocabulary.csv`: the 533 terms the tagger draws on, built from
Spoonflower's taxonomy and our own research.

| Column | Values |
|---|---|
| `term` | The term, lowercase |
| `category` | `style`, `use`, `mood`, `pattern`, `color`, `technique` |
| `source` | `spoonflower` (195 terms that are Spoonflower's own) or `other` (338) |

## How it is used

- **Tagging:** tags come from this list. The design's motif (fox, mushroom…)
  is not in the list: the tagger names it freely from the image as a `subject` tag.
- **Taxonomy coverage:** the share of tags with `source = spoonflower` is part
  of the tag-searchability dimension, because Spoonflower's shop filters only
  find designs whose tags use its terms.
- **Spelling:** Spoonflower's spelling wins, so a synonym maps to the
  Spoonflower term instead of getting its own entry.
