# `tabs`: the same thing in two or more forms

| Key | What it holds |
|---|---|
| `tabs` | two or more, each `label` and `text`; opt. `lang`, `mark`, `note`, `facts` |
| `title` | the line under the figure |

- `lang` is the code language of the text; `lang: plain` shows the text as words.
- `mark` lists the lines the tab changes, counted from 1.
- `facts` is one quoted line of `key: value` pairs joined by ` · `, set in the code face at the
  right of the words (under code), so the forms can be compared at a glance.

```parallax
kind: tabs
tabs:
  - label: CLI
    lang: bash
    text: app run --fast
    facts: "workers: 4 · cache: on"
  - label: Python
    lang: python
    text: run(fast=True)
    facts: "workers: 4 · cache: on"
```
