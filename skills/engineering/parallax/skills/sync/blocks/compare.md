# `compare`: before and after under one slider

| Key | What it holds |
|---|---|
| `before`, `after` | each `label` and one of `image`, `text`, `svg`; opt. `tone` (default `lead-1`, then `lead-2`) |
| `note` | a small line under the slider: what the picture enlarges, what it leaves out |
| `script`, `inputs` | with an `image`: the repository script that makes it and what it reads |
| `title` | the line under the figure |

- The slider uncovers `before` from the left over `after`. Each label sits over its end in its
  pane's tone, and the pane's ground takes the tint.
- An `svg` pane is an inline sketch drawn with `s0` and `f0`, which take the pane's tone. Draw both
  on the same `viewBox` so the halves line up.
- An image follows the rules of "Clips and pictures from code" in `../SKILL.md`.

```parallax
kind: compare
before:
  label: Before
  text: 12 s
after:
  label: After
  text: 3 s
```
