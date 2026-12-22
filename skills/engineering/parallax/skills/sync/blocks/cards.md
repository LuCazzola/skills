# `cards`: a few parts side by side; the chapters that follow

| Key | What it holds |
|---|---|
| `cards` | one or more, each with at least a `title` or a `text`; opt. `chips`, `picked`, `code`, `tone`, `id` |
| `from` | `chapters`: one card per page that follows this one in its menu section; leave out `cards` |
| `layout` | `grid` (the default: side by side), `list` (one under another, each title on the line of its text), `stack` (one under another, each title over its text) |
| `edge` | the side the tone colours: `top` (the default in a grid), `left` (in a list or stack), `none`; a card without a tone has no edge |
| `titles` | `code`: the titles in the code face (the keys of a file) |
| `title` | the line under the figure |

- `chips` are a part's choices, `picked` the chosen ones (each must be one of `chips`).
- `id` gives a card an anchor.
- A grid with `edge: left` draws small key cards that wrap.
- `from: chapters` draws each card with its number, its title and its front matter's
  `description`, the whole card a link. On the home chapter it sits in
  `<div class="px-wide px-bare" markdown>`.
- Cards beside a section's text stand on the page, without the figure card around them.

```parallax
kind: cards
cards:
  - title: Store
    chips: [disk, memory]
    picked: [disk]
    tone: deep
    code: src/store.py
  - title: Queue
    text: One per worker.
```

## Keys `tools/ideas.py` writes

The Ideas page is generated; these keys are for it, and a page rarely needs them.

| Key | What it holds |
|---|---|
| card `badge` | a short id in the tone's tint (stands for `title`) |
| card `meta` | a line beside the badge (a date) |
| card `tags` | a few short words or paths |
| `filter` | `tags`: a pill per tag over the cards; `folder`: a pill per top folder of the paths; needs cards with `tags` |
| `clamp` | a number of characters, 40 or more: a longer text is cut, with a button that opens it |
