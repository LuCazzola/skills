# `plot`: a value that follows a rule

Two forms: a curve (`y` and `expr`), or a number line (no `y`, `marks`).

| Key | What it holds |
|---|---|
| `x` | `min`, `max`; `label` (opt. on a number line) |
| `y` | `label`, `min`, `max`: the curve form |
| `expr` | y from `x` and the parameter: the curve form |
| `marks` | the dots of a number line, each `label` and `x`; opt. `tone` |
| `param` | one slider: `name`, `min`, `max`; opt. `label`, `step`, `value` |
| `code` | the file that applies the rule |
| `title` | the line under the figure |

- `expr` uses `+ - * / **`, brackets and `min`, `max`, `abs`, `sqrt`, `exp`, `log`, `sin`, `cos`,
  `floor`, `ceil`, `pow`, and only `x` and the parameter's name. Write the rule the code applies
  and name its file under `code`.
- On a number line each mark is a dot, labelled under it. A mark whose `x` is an expression of the
  parameter moves with the slider and reads `label = value` above it (`label: w` reads "w = 2.5");
  give it the tone of the result.

```parallax
kind: plot
x:
  label: attempt
  min: 0
  max: 6
y:
  label: wait (s)
  min: 0
  max: 64
param:
  name: base
  min: 1
  max: 3
  step: 0.5
  value: 2
expr: min(60, base ** x)
code: src/retry.py
```
