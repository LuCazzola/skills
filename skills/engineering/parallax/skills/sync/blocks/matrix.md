# `matrix`: values between named things

Numbers draw shaded squares; words draw a table in the look of a Markdown table.

| Key | What it holds |
|---|---|
| `labels` | the rows' names, two or more |
| `rows` | one list of values per label |
| `columns` | the columns' names; one name more names the column of the labels |
| `tones` | words: a tone per word (`yes: lead-1`); a `lead-1` or `deep` word is also bold |
| `shade` | numbers: `up` (the default: larger is darker) or `down` |
| `numbers`, `headers` | numbers: `false` keeps the colour only |
| `mark` | a label whose row stands out |
| `title` | the line under the figure |

- Without `columns` the matrix is square: each row has one value per label.
- `numbers: false` and `headers: false` need a matrix of numbers and a `title` that says what the
  colours mean: a small grid beside the drawing it belongs to (both in one section share a card).
- A value in backticks is set in the code face; a whole column in backticks reads as names or paths.
- A plain Markdown table is the right form when no word needs a colour.

```parallax
kind: matrix
columns: [Request, cached, cost]
labels: [GET, POST]
rows:
  - [yes, "`0 ms`"]
  - [no, "`40 ms`"]
tones:
  yes: lead-1
  no: muted
```
