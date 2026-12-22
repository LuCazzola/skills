# `status`: checks and their state; a short list of measures

| Key | What it holds |
|---|---|
| `items` | one or more, each `label` and `state` (or `states`: a state per mode); opt. `text`, `value`, `tone` |
| `modes` | opt.: the modes; each item then gives `states`, one per mode |
| `legend` | per state a tone, or a `label` and a `tone` |
| `layout` | `grid` (the default) or `list` |
| `labels` | `code`: the labels in the code face, as the keys of a file |
| `title` | the line under the figure |

- A `grid` draws a lamp card per check, with mode tabs over it when there are `modes`. Every item
  of a grid has a `state`.
- A `list` draws one row per item, its state or `value` at the right in its tone; it may leave out
  `state`. An item's own `tone` colours its value.
- State and mode names are keys: letters, digits and dashes. A dash reads as a space on the page,
  so `not-applicable` shows as "not applicable".
- In the legend, `muted` means the check does not apply in that mode: the lamp is hollow and its
  card faded. Give `muted` to no other state.
- In a set-apart section (`data-box`) a list stands without the figure card around it.

```parallax
kind: status
modes: [fast-path, slow-path]
legend:
  runs: lead-1
  not-applicable:
    label: n/a
    tone: muted
items:
  - label: size
    states:
      fast-path: runs
      slow-path: not-applicable
```

```parallax
kind: status
layout: list
items:
  - label: p50
    value: 12 ms
  - label: p99
    value: 80 ms
    tone: lead-2
```
