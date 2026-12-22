# `cells`: rows of cells

Two forms: one row in named groups (`groups`), or rows per case that form step by step
(`legend` and `cases`).

## The `groups` form: the fields of a record, the numbers of a vector

| Key | What it holds |
|---|---|
| `groups` | two or more, each `id`, `label`, `width` (a whole number of cells); opt. `tone`, `text`, `code` |
| `selected` | the group shown first |
| `title` | the line under the figure |

A click on a group's cells or chip shows its `text`; its name links to its first `code` path.

```parallax
kind: cells
selected: body
groups:
  - id: head
    label: header
    width: 4
    tone: lead-1
    code: src/record.py
  - id: body
    label: body
    width: 12
    text: The payload.
```

## The `cases` form: rows per case, forming under a slider

| Key | What it holds |
|---|---|
| `legend` | a letter each: `label`; opt. `tone` or `ramp` (two tones), `fixed` |
| `cases` | one or more, each `label` and `rows` (each `cells`, a string of legend letters; opt. `label`); opt. `text` |
| `selected` | the case shown first |
| `steps` | a whole number: adds a run button (it reads Pause while it runs, about 3 s) and a slider |
| `run`, `slider` | the words on the button and by the slider; need `steps` |
| `noise` | `fade` (the default: stripes over every cell that fade as the steps go down) or `cells` (the cells form one by one); needs `steps` |
| `key` | `swatches` (the default) or `words`: no swatch row, and the `title` says in words what each colour holds |
| `title` | the line under the figure |

- A mode tab per case redraws the rows.
- A `fixed` mark is never noisy. A `ramp` mark shades a run of its cells from the first tone to the
  second along an ease curve.

```parallax
kind: cells
title: What a cache serves, as the requests go by
selected: pinned
steps: 40
run: Replay the requests
slider: requests left
legend:
  P:
    label: pinned by the operator
    tone: lead-2
    fixed: true
  C:
    label: filled from the origin
    tone: lead-1
  M:
    label: moving to the new origin
    ramp: [lead-1, accent]
cases:
  - label: cold start
    text: Every slot starts empty and fills from the origin.
    rows:
      - cells: CCCCCCCCCCCC
  - label: pinned
    text: Pinned slots never leave; the rest fill as requests arrive.
    rows:
      - cells: PPCCCCCCCCPP
```
