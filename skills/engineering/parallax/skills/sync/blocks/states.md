# `states`: states and what moves between them

| Key | What it holds |
|---|---|
| `states` | two or more, each `id` and `label`; opt. `text`, `code` |
| `transitions` | one or more, each `from` and `to` (state ids); opt. `label` |
| `title` | the line under the figure |

```parallax
kind: states
states:
  - id: queued
    label: Queued
  - id: running
    label: Running
transitions:
  - from: queued
    to: running
    label: a worker takes it
```

For a sequence the reader scrolls through, a story with this block as its figure lights the state
each section names (`../SKILL.md`, "A page told as a story").
