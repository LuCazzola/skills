# `flow`: steps in order

Read this when a page uses `kind: flow`. The shared rules (the YAML subset, `id`, `code`, `tone`,
`link`) are in `../SKILL.md`, "Blocks a reader can use".

## Keys every layout reads

| Key | What it holds |
|---|---|
| `steps` | two or more, each `id` and `label`; opt. `note` (a short second line in the code face: a shape, a call), `text`, `code`, `fields` (`Writes: out/*.json`), `link`, `tone`, `only` |
| `layout` | `row` (the default), `down`, `cards`, `ring`, `two-way`, `tree` |
| `selected` | the step open first; only in a flow whose steps say something |
| `variants` | the cases the flow has (two modes, two sizes): names, or each a `label` with a `note` (the line under the switch while it is picked) |
| `variants_label` | the words before the switch (`Chain of`) |
| `title` | the line under the figure |

- A step with `only` shows in those variants alone. One step told per variant keeps one `id`: two
  steps may share it when their `only` lists do not overlap.
- A flow whose steps say nothing (no `text`, `code` or `fields`) is still: no buttons, no panel,
  and a step with a `link` is a link.
- `tone` on a step: `lead-1` the way in, `lead-2` the way back.
- The check refuses a key the layout does not read, and a step key of another layout.

```parallax
kind: flow
selected: receive
variants: [small file, large file]
steps:
  - id: receive
    label: Receive
    note: POST /upload
    text: The server reads the size first.
    code: src/upload/receive.py
  - id: chunk
    label: Split in chunks
    only: [large file]
  - id: store
    label: Store
    tone: lead-2
```

## `layout: row`

Equal tiles with their number. A click opens the step's panel under them, tinted with its tone:
its `text`, `code`, `fields` and `link` (shown as `Chapter N: Title →`).

| Key | What it holds |
|---|---|
| `above`, `below` | a bar over or under the tiles: what frames every step (the config that names them, the check that judges them); each `label`, opt. `text`, `code`, `link` |

As the page's opening figure (in the dark band), a still row is a strip of numbered cards, one per
section below.

## `layout: down`

A numbered list, a line under each step: the steps' names and calls. No keys of its own. Alone in
a section, it stands without a card.

## `layout: cards`

Each step a card with its number, its label in the code face, its `tag` and its whole text: a
chain the reader reads one stage at a time.

| Key | What it holds |
|---|---|
| `forward`, `back` | the names of the two ways, on a twin arrow between every two cards (`apply` down, `invert` up) |
| `ends` | two pills, before the first card and after the last; each `label`, opt. `note` |
| step `tag` | a badge in the step's tone |
| step `caption`, `state` | in a story's steps column: what the figure shows while this card is read |

## `layout: ring`

A loop on a circle, the first step at the top.

| Key | What it holds |
|---|---|
| `centre` | the words inside the ring |
| `centre_note` | a second line under `centre`, in the code face |
| `play` | `true`: a marker goes round and lights the step it passes (still with reduced motion) |

## `layout: two-way`

The way out left to right; the steps with `way: back` right to left under it.

| Key | What it holds |
|---|---|
| `forward`, `back` | the names of the two ways, by the top row and the bottom row |
| `turn` | the words on the step down between the rows |
| step `way` | `back`: the step is on the bottom row |
| step `via` | the arrow into the step: a word, or a list of one or two (over and under it) |

`forward` and `back` mean the same in `cards` and `two-way`: `forward` names the way in reading
order, `back` the way against it.

## `layout: tree`

The first step is the source at the top; the others hang under it on one line.

| Key | What it holds |
|---|---|
| step `value` | a value at the step's right (a tolerance, a size) |
