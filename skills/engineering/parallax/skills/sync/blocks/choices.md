# `choices`: options the reader sets, and the text they rebuild

| Key | What it holds |
|---|---|
| `text` | the command or file, with `{holes}` |
| `values` | each hole's value when nothing is picked |
| `groups` | one or more, each `id`, `label`, `pick` (`one`, `many`, `one-or-none`), `options` (two or more, each `label`; opt. `text`, `sets`, `width`, `tone`, `fixed`, `note`); opt. `form`, `sep`, `count`, `bar` |
| `lang` | the code language of the text |
| `file`, `file_note` | the path the text copies, and a short line beside it |
| `same` | a comment after the text while nothing differs (`# the defaults`) |
| `note` | a short line at the end |
| `title` | the line under the figure |

- A hole that differs from its value is set in lead-2. A line made of empty holes alone is left
  out, so an option can add a line.
- `pick: one` (pills) starts on its first option. `one-or-none` starts on none, and a second
  click unpicks. Every group lists two options or more.
- A `many` group (toggle chips, each in its `tone`) starts with all on; its label adds "select to
  switch off", and a click switches one off unless it is `fixed`. With `form`, it fills the hole
  named by its `id`: the picked labels joined by `sep` (default `,`) in place of `{picked}`;
  while all are on, the hole keeps its value. Only a `many` group takes `form` and `sep`.
- A picked option `sets` holes. An option's `note` follows its label (`required`).
- `width` is an option's size: `count: "{n} numbers per row"` adds their sum to the group's label,
  `bar: true` draws one cell per unit under the group; both need a `width` on every option.
- Options with `text` are cards, and the text stands beside them, under its `file` path and
  `file_note`; else all stands in one card, the text under the options. The text of a `file` is a
  short copy of it: keep each line as the file has it.

```parallax
kind: choices
text: "app run{mode}"
values:
  mode: ""
same: "# the defaults"
groups:
  - id: mode
    label: Mode
    pick: one
    options:
      - label: fast
      - label: safe
        sets:
          mode: " --safe"
```
