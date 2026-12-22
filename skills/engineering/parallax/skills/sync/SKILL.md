---
name: sync
description: Use in a repo with docs/parallax/parallax.toml when code changed and docs may need to follow, when a hook says to run parallax:sync, or when finishing a change.
---

# Sync

Only for a repo with `docs/parallax/parallax.toml`; elsewhere this skill does not apply, so carry
on normally.

**The code is the oracle, docs follow, and neither implies correctness.** Sync moves pages
to what the code does now. It edits docs only, never code.

## Steps

1. Read the change: `git status` and `git diff`, plus any commits made this turn.
2. Find the pages that state something about it: grep `docs/parallax/pages/` for each changed path (User
   Guide pages list theirs on the `Code:` line) and for the names, flags, defaults, config
   keys and formats that changed. Include `CLAUDE.md`. Done when every changed thing has
   been searched for.
3. Edit each stale statement to what the code does now, in the smallest edit, leaving the
   surrounding prose as it is. A stated reason stays unless the code contradicts it. Update `docs/parallax/pages/agent-guide/map.md` when files moved.
4. Add a page or section only when the change introduces a new subsystem or design decision.
   Place it by meaning (below). A reason the user gave you counts as confirmed; a reason you
   inferred gets the mark:

   ```markdown
   !!! warning "Inferred, not confirmed"
       <the reason>
   ```

5. Run `python3 docs/parallax/tools/check_docs.py` and the strict build from
   `docs/parallax/pages/agent-guide/testing.md`. Fix what they report by editing docs: a missing path means the
   page is wrong.
6. Call `parallax:dive` when what you wrote looks wrong, when you are unsure you read the
   code correctly, or when the change touches a design decision or new subsystem.
7. Report the pages changed, or "nothing to update" when no page stated anything about it.

## The page moves, always

Every stale statement is corrected in this sync, including when the new behaviour looks like
a bug or you cannot tell what was intended. State what the code does, in plain words with the
value it has: "Login tokens have a TTL of 0 seconds (`TOKEN_TTL_S`)." A strange statement in
the docs is useful, because it is what makes someone ask why. Then step 6 raises the doubt.

| Thought | Reality |
|---|---|
| "I can't tell what this value is meant to mean, so I'll leave the sentence" | Quote the value. A stale sentence hides the change. |
| "This looks like a bug, I'll wait for an answer first" | Update the page, then call `parallax:dive`. Both happen now. |
| "The doc is right, so the code should change" | The code is the oracle. A doubt goes to `dive`; the code stays. |
| "No time before the release" | A one-line edit is the fast path. |

## Placing new material

Group by how the system is understood, never by folder or file type. The nearest section's
index says what belongs there. If a page fits nowhere, the grouping may be wrong: propose
regrouping to the user. Agent Guide pages hold what the code cannot say quickly, and point to
code rather than paraphrasing it. Keep out counts that rot and per-change log entries.

## Writing the User Guide

The User Guide narrates the repository to a person: what it is, why it exists, and its parts,
one chapter after the other. It reads like a walkthrough of the project, with pictures the reader
can click, switch and drag. Its goal is that the reader's picture of the system and the agent's
agree. Exact narration reaches that goal: a reader who meets the real values, names and limits
sees for themselves where the system differs from what they expected.

The guide is not three things:

- **Not a tutorial or a how-to.** It does not lead the reader through commands to a first
  result. Commands and recipes belong to the Agent Guide and the README.
- **Not a list of hints**, such as "you may expect X, but". It says what the code does, and the
  reader finds the difference.
- **Not generic.** "The data is prepared and normalised" hides everything. Name the value, the
  condition and the limit: "a spread below 1e-4 becomes 1.0, so a joint that never moves is not
  divided by zero." A narration that stays general hides the drift that parallax exists to show.

The nav order is the reading order. The home chapter (`user-guide/index.md`) comes first:

1. The logo, when the repository has one, and one sentence that says what kind of thing the
   project is (a library, a framework, a service, a toolbox). Use the owner's word for it, from
   the README, the goals or the owner; never call it by one of its parts.
2. Why it exists: the problem before it, in a few sentences.
3. One picture of how the parts connect. Each part names the chapter that tells it.
4. What the project claims, with its evidence (measured numbers), when it claims anything.
5. How to read the guide: one line per chapter, with the question that chapter answers.

The chapters follow, each part in the order a request or a piece of data travels through it.
Sections are chapters too: a section's index opens it with the picture of that part, and its
pages follow in reading order.

Every other User Guide page has these parts, in this order:

1. The `Code:` line.
2. **The opening:** what the subject is and why it exists, then one or two sentences that pick
   up from the page before it and name the question this page answers.
3. **The walk:** text and pictures in turn. A picture comes each time the text describes steps,
   branches, states, parts that talk to each other, or a value changing over time. It uses the
   words the prose uses.
4. **The reasons**, inside the walk: lean prose that follows the picture in the picture's order
   and explains why. The picture carries the shape; the prose carries the commitments. Each
   statement is one a reader could find wrong: it names the value or condition in the code and
   says what follows from it, as in "Uploads above 50 MB are rejected (`MAX_UPLOAD_MB`) before
   the file is read, so a too-large upload fails with no entry in the audit log." Follow each
   branch and limit to its consequence, the odd ones above all. Plain words, exact facts.
5. **The question, in the front matter:** `description:` holds the question this page answers,
   in one sentence. The theme shows it in the "Next chapter" band at the foot of the page before.
   A page writes no closing link of its own.

A page too long for one picture is split into numbered sections (`## 1) Title {#anchor}`), one
per step of its story, and each section gets parts 3 and 4. When one picture holds all the steps,
write the page as a story instead ("A page told as a story", below).

### The style

When `docs/parallax/parallax.toml` says `user_guide_style = "ste100"`, every User Guide page
follows these rules, except the pages listed under `style_pending`. They are the manner of
ASD-STE100 (Simplified Technical English). A reader holds a picture built from short, exact
sentences, and a reader whose first language is not English reads them as well.

- **One fact in each sentence, 20 words at most.** When 20 words cannot hold the fact, write two
  sentences; never drop the half that did not fit.
- **Active voice, present tense.** "The loader rejects the file", not "the file is rejected".
- **One word for one thing.** A name you used stays the same to the end of the guide.
- **A word of this repository is explained in passing, where it first appears on the page:** "the
  manifest (the file that lists a rig's joints)". The User Guide has no glossary; the Agent
  Guide keeps its own.
- **The page opens with what its subject is and why it exists**, before it picks up from the page
  before it.
- **Examples explain the mechanism.** Give cases a reader can check against their own: "for
  example, two cases". A dataset, file or function name only illustrates the case. The reader
  must be able to tell where the system differs from their picture without knowing those names.

`python3 docs/parallax/tools/check_docs.py --style` lists the sentences over 20 words. Run it
after you write or rewrite a page, and fix what it lists on that page. When you rewrite a page
that was under `style_pending`, take it off the list. A sentence in a page you did not touch
stays: the smallest edit still holds.

## Pictures

People take in a structure faster from a picture, and a picture written as text is one an
agent can read, grep and correct. Use two kinds:

- **Boxes and arrows** (a flow, states, a sequence, parts and their links): a ` ```mermaid `
  block. Tint a group with the palette's first lead colour, as in `style <id> fill:#2f6db326,stroke:#2f6db3`.
- **What Mermaid cannot draw** (a value over time, a timeline, geometry): an inline SVG sketch.

  ```html
  <div markdown="0">
  <svg class="parallax-fig" viewBox="0 0 860 200" width="100%" role="img"
       aria-label="One sentence saying what the figure shows.">
  <line class="grid" x1="110" y1="28" x2="110" y2="190"/>
  <path class="s1" d="M110,150 C200,150 240,70 400,70"/>
  <circle class="f2" cx="400" cy="70" r="5"/>
  <text class="note" x="414" y="74">reply arrives</text>
  </svg>
  </div>
  ```

  It is a sketch: a few shapes and curve commands, short enough to read as text. The classes
  come from `stylesheets/extra.css` and follow light and dark mode: `s1` to `s6` stroke,
  `f1` to `f6` fill, `grid`, `axis`, `note`, `faint`, `dash`. `s1` and `s3` are the palette's two
  lead colours, `s4` its accent. A process in steps gets one small figure per step, on the same
  axes.

Every picture obeys two rules:

- **No part covers another.** Draw lines and arrows first and boxes after, so that a box hides
  the end of a line and no line crosses a box or its text. A label sits beside a line, never on
  it. Leave room for the longest label: no text runs past its box or into another. Render the
  page and look at it before you call the picture done.
- **The shape follows the structure.** One source with branches is a tree that goes down: the
  source on top, the branches one under the other. A sequence goes across, or down on a narrow
  page. A loop is a ring.

### The look

The theme owns the look, so every page of every repository reads the same way:

- the menu on the left, which stays in view, opened by the logo;
- the palette in `stylesheets/palette.css`, made from the logo: its colours lead, and a deeper
  step, a tint, the ink and one more accent complete them;
- the "Next chapter" band across the whole width at the foot of each page;
- with azimuth, the Ideas page (`ideas.md`) between the User Guide and the Agent Guide, filled
  from azimuth's ideas table when the site builds.

A page adds no colours, fonts or layout of its own. A figure takes its colours from the classes
above, so it follows the palette and the dark mode. The theme gives a page of the User Guide
these few means, written in Markdown:

- `![name](../assets/logo.png){ .px-logo }` before the title of the home chapter;
- `{ .px-lead }` on the line after the opening paragraph, for the sentence that says what the
  project is;
- `## Title { data-kicker="Why it exists" }`: a small label over a section title, which says the
  section's role;
- `<div class="grid cards" markdown>` around a list: the chapters as cards, on the home chapter;
- `hide: [toc]` in the front matter, when the page is read top to bottom and its titles are few.

The numbers before the chapters in the menu and the "Chapter N" label over each title come from
`javascripts/parallax.js`, in nav order: never write them by hand.

### Blocks a reader can use

In the User Guide, a picture the reader can click, switch or drag says more than a still one. A
` ```parallax ` block declares such a picture as a small YAML text. `javascripts/parallax.js`
draws it; `check_docs.py` fails when a block has the wrong shape or cites a path that does not
exist. Without JavaScript the reader sees the text. Mermaid stays for the Agent Guide and for
what these kinds cannot say (a sequence, classes).

| `kind` | Use it for | Keys |
|---|---|---|
| `flow` | steps in order; the reader clicks a step to read it | `steps` (each `id`, `label`, opt. `text`, `code`, `only`), opt. `title`, `direction` (`right`, `down`), `variants`, `forward`, `back` |
| `states` | states and what moves between them | `states` (each `id`, `label`, opt. `text`, `code`), `transitions` (each `from`, `to`, opt. `label`), opt. `title` |
| `plot` | a value that follows a rule; one slider changes one parameter | `x`, `y` (each `label`, `min`, `max`), `expr`, opt. `param` (`name`, `min`, `max`, opt. `label`, `step`, `value`), `title`, `code` |
| `compare` | before and after under one slider | `before`, `after` (each `label` and one of `image`, `text`), opt. `title`; with an image: `script`, opt. `inputs` |
| `tabs` | the same thing in two or more forms (CLI and API, two configs) | `tabs` (each `label`, `text`, opt. `lang`), opt. `title` |
| `media` | a clip or picture that code produced | `src`, `script`, `caption`, opt. `inputs` |

````markdown
```parallax
kind: flow
title: How an upload becomes a record
variants: [small file, large file]
forward: data
back: errors
steps:
  - id: receive
    label: Receive
    text: The server reads the size first.
    code: src/upload/receive.py
  - id: chunk
    label: Split in chunks
    only: [large file]
  - id: store
    label: Store
```
````

- The YAML is a fixed subset: nested keys and lists, `key: |` for a block of text, `[a, b]`, and
  plain or quoted values. Quote a value that holds `: ` or starts with `[`, `-` or `#`.
- An `id` is lower-case letters, digits and dashes. `code` is a path from the repository root.
- `variants` names the cases a flow has (two modes, two sizes); a step with `only` shows in those
  cases alone. `forward` and `back` name what travels each way (data, errors).
- `expr` gives y from `x` and the parameter, with `+ - * / **`, brackets and `min`, `max`, `abs`,
  `sqrt`, `exp`, `log`, `sin`, `cos`, `floor`, `ceil`, `pow`. Write the rule the code applies and
  name its file under `code`.
- A block states things, so it follows the code like any sentence: step 3 corrects it.

### Clips and pictures from code

When what the code produces is a movement or an image (a render, a trajectory, a plot of real
output), show that, not a description of it.

- A script in the repository makes the file. The block names the script (`script`) and what it
  reads (`inputs`). Never draw or edit such a file by hand: it would stop following the code.
- The file lives under `docs/parallax/pages/` and `src` (or `image`) is its path from that folder.
- Keep it small: a short loop, a few hundred kilobytes; mp4 or webm for a clip, svg or png for a
  picture. The caption says in words what the reader sees.
- `check_docs.py` fails when the script or an input was committed after the file: run the script
  again and commit the new file with the change.
- The repository has no script for it? Say so in the report and write the page without the clip.
  A new script is a code change, not part of a sync.

### A page told as a story

A page whose subject is a sequence (a request, a pipeline, a life cycle) is told as a story: one
figure stays in view while the reader scrolls the steps, and the step being read lights up in
the figure. Use it only when one figure holds every step; other pages keep the plain shape.

```html
<div class="parallax-overview" data-label="Overview" markdown>
What the subject is and why it exists, then where the page picks up.
<div class="parallax-short" markdown>
Two or three sentences: the whole page for a reader who stops here.
</div>
</div>

<div class="parallax-story" data-label="Step by step" markdown>
<div class="parallax-figure" markdown>
(one flow or states block; or an inline SVG whose shapes carry data-part="<id>")
</div>
<div class="parallax-steps" markdown>

## 1) Receive {#receive}

(the reasons for this step)

## 2) Store {#store}

</div>
</div>

<div class="parallax-end" data-label="Summary" markdown>
What the reader now knows, in a few lines.
</div>
```

- Three parts, in this order, each with its `data-label`: overview, step by step, summary.
- Every `div` carries the `markdown` attribute, and a blank line separates it from a fenced block.
- Each section's id is the `id` of its part in the figure. `check_docs.py` fails on a section
  that names no part.
- The `Code:` line stays above the overview. The stylesheet sets the spacing; add none.

A colour means one thing per picture, and a line under the picture says what. A picture states
things, so it follows the code like any sentence: step 3 corrects a stale label, arrow or
`aria-label`. A new page goes where the story needs it in the nav. The page after it gets its
opening rewritten to pick up from the new page; the new page's `description` fills the band of
the page before it.
