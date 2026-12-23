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
   surrounding prose as it is. A stated reason stays unless the code contradicts it. Update `docs/parallax/pages/agent-guide/map.md`, if the repo keeps one, when files moved.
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
code rather than paraphrasing it. When `parallax.toml` has an `[explorer]` table, agents find code
with that tool: write only decisions, measured facts, recipes and how to test, and no map. Keep out counts that rot and per-change log entries.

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
  condition and the limit: "a spread below 1e-4 becomes 1.0, so a column that never changes is not
  divided by zero." A narration that stays general hides the drift that parallax exists to show.

The nav order is the reading order. The home chapter (`user-guide/index.md`) comes first:

1. The logo, when the repository has one, and one sentence that says what kind of thing the
   project is (a library, a framework, a service, a toolbox). Use the project's own word for it,
   from its README or its goals, or ask the user; never call it by one of its parts.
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
  shard (the part of the table that one server holds)". The User Guide has no glossary; the Agent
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

The theme owns the look, so every page of every repository reads the same way: the menu, the
palette in `stylesheets/palette.css` (made from the logo: its colours lead, and a deeper step, a
tint, the ink and one more accent complete them), the frame around every page, and the "Next
chapter" band at the foot of each chapter, which shows the next page's `description`. The numbers
before the chapters in the menu and the "Chapter N" label over each title come from
`javascripts/parallax.js`, in nav order: never write them by hand. With azimuth, the Ideas page
(`ideas.md`) stands between the User Guide and the Agent Guide; `tools/ideas.py` writes it from
azimuth's ideas table when the site builds.

A page adds no colours, fonts or layout of its own: it writes the settings below and nothing more.
A figure takes its colours from the classes above, so it follows the palette and the dark mode.
`check_docs.py` fails on a `px-` class the theme does not offer to pages.

The start page (`index.md`, reached from the logo) is one narrow column: the logo, the title, one
short paragraph, a short list of key features, the map of these docs, and last the
code-is-the-oracle note, drawn small. Its template's comments
say what each part holds. The Agent Guide and the API pages are plain text in the same frame.

#### Page settings

| Write | Where | What it does |
|---|---|---|
| `![name](../assets/logo.png){ .px-logo }` | the line before the title of the home chapter (`assets/logo.png` on the start page) | the opening becomes a white band, the logo beside the title (over it on the start page) |
| `{ .px-lead }` | its own line, right under the opening paragraph | the sentence that says what the project is, larger |
| `{ data-kicker="1 · The role" }` | the end of a `##` title | a small label over the title that says the section's role. On the `#` title of a page outside the User Guide (Ideas, the start page) it replaces "Chapter N" |
| `data-figure="left"` or `"right"` | in a `##` title's attributes | the side of the section's figure, when the design wants one (else right, then left, in turn) |
| `data-box="lead-2"` or `"lead-1"` | in a `##` title's attributes | the section set apart in a tinted box, for the one section the reader must not miss (what nothing checks yet, a known limit); `"muted"` sets it apart in a white box. On a `#` title it colours only the kicker |
| `<div class="px-wide" markdown>` | around a figure | the figure across the page, under the text: for a figure too wide for half the page (a long flow, many cards, a file with its changes) |
| `px-light` with `px-wide` | the page's opening figure | a white card across the page, not the dark band |
| `px-bare` with `px-wide` | around a figure | the figure without its frame |
| `data-play="900"` | on a drawing's `<svg>` | its `px-pose` shapes show one at a time, a new one every 900 ms (shapes with the same `data-part` show together): a window that moves, a pose that changes |
| `hide: [toc]` | the front matter | no list of titles, when the page is read top to bottom and its titles are few |

- Every User Guide page carries `data-kicker` on its `##` titles (or tells a story): the kicker is
  what lays it out as a chapter. A page with no section, such as Ideas, gets the frame from a
  kicker on its `#` title: `# Ideas { data-kicker="Ideas" data-box="lead-2" }`. `check_docs.py`
  fails a User Guide page with no kicker.
- An attribute list goes at the end of a title, or on its own line right under the paragraph it
  marks, with no blank line between; anywhere else Markdown shows it as text, and `check_docs.py`
  fails on it. Quote a value that holds a space, with straight quotes.
- `check_docs.py` fails on a `data-figure` or `data-box` value outside the table and an empty
  `data-kicker`.

#### A chapter's layout

The theme lays out a chapter from plain Markdown:

- The `Code:` line (or a `Source:` line, which works the same) goes above the `#` title or right
  under it; the theme sets it small over the title, then the title and the `.px-lead` sentence.
  `check_docs.py` fails on one under a `##` title.
- The page's first figure, before any section, stands in the dark band: across the page when it is
  a flow in a line or sits in `px-wide`, else in a dark card beside the title, the lead and the
  opening paragraphs.
- Each section becomes a row: its text on one side, its figures and code blocks in a card on the
  other. A section whose figures all sit in `px-wide` shows them across the page, under the text.
  A section with no figure puts its title beside its text.
- A card that holds only a table or only code blocks is that table or those blocks; one drawing
  and one code block share one card, the drawing beside the code.
- Without JavaScript no `px-pose` shape shows, so draw the rest of a playing drawing with plain
  shapes.

So write each section as a short text and one figure that carry the same story. The text of a
section fits beside its figure: three to six sentences, about the figure's height. A fact that
does not fit the row belongs to the next section, or to the Agent Guide. A drawing in a card is
drawn at the card's size: an SVG `viewBox` about 440 wide, labels of 11 to 13 units, so the text
reads at its own size. A figure wider than that comes out small. Besides `s1`..`s6` and
`f1`..`f6`, a drawing has `s0` and `f0` (the ink), and on `text`: `mono` (the code face), `b`
(bold), `sm` and `md` (11.5 and 13 units), `on` (dark words on a filled box in the dark band).

A switch between choices in a custom figure uses the frame's look: `px-switch` (pills, the body
face) or `px-switch px-modes` (tabs, the heading face), with `aria-pressed="true"` on the chosen
one.

### Blocks a reader can use

In the User Guide, a picture the reader can click, switch or drag says more than a still one. A
` ```parallax ` block declares such a picture as a small YAML text. `javascripts/parallax.js`
draws it; `check_docs.py` fails when a block has the wrong shape or cites a path that does not
exist. Without JavaScript the reader sees the text. Mermaid stays for the Agent Guide and for
what these kinds cannot say (a sequence, classes).

Each kind has a reference next to this file, `blocks/<kind>.md`: its keys, a short example and
how it lays out. Read the one you use, and only that one.

| `kind` | Use it for |
|---|---|
| [`flow`](blocks/flow.md) | steps in order, in one of six layouts: tiles the reader selects, a numbered list, cards to read in a story, a loop, a way out and back, one source and its branches |
| [`states`](blocks/states.md) | states and what moves between them |
| [`plot`](blocks/plot.md) | a value that follows a rule, one slider changing one parameter; or points on one line |
| [`compare`](blocks/compare.md) | before and after under one slider |
| [`tabs`](blocks/tabs.md) | the same thing in two or more forms (CLI and API, two configs, three readings) |
| [`media`](blocks/media.md) | a clip or picture that code produced |
| [`cards`](blocks/cards.md) | a few parts side by side, each with its choices; the chapters that follow |
| [`cells`](blocks/cells.md) | a row of cells in named groups (the fields of a record, the numbers of a vector); or rows of cells per case, forming step by step under a slider and a run button |
| [`status`](blocks/status.md) | checks and their state, in one mode or several; a short list of measures |
| [`matrix`](blocks/matrix.md) | values between named things: numbers as shaded squares, words as a table |
| [`choices`](blocks/choices.md) | options the reader sets and the command or file they rebuild; one file and the ways to change it |

Which kind:

- **An order of steps** that runs one way is a `flow`; states the system moves between, back and
  forth, are `states`. Pick the flow's layout by the shape: `row` for stages to select, `down` for
  a short list of calls, `cards` for a chain read one stage at a time, `ring` for a loop,
  `two-way` for a way out and back, `tree` for one source and its branches.
- **A list of checks** with a state each (one or several modes) is a `status` grid; a few measures
  with their values are a `status` list; parts the reader compares, each with words or choices,
  are `cards`; the keys of a file, each with a short line, are `cards` with `edge: left` and
  `titles: code`.
- **Values between named things**: numbers are a `matrix`; words that need a colour are a `matrix`
  with `tones`; words with no colour are a plain Markdown table.
- **The same thing in fixed forms** is `tabs`; options the reader combines into one command or
  file are `choices`.
- **A value that follows a rule** is a `plot`; before and after is `compare`; output a script
  makes is `media`; the layout of a record is `cells` with `groups`; rows that form step by step
  are `cells` with `cases`.

Rules for every kind:

- The YAML is a fixed subset: nested keys and lists, `key: |` for a block of text, `[a, b]`, and
  plain or quoted values. Quote a value that holds `: ` or starts with `[`, `-` or `#`, and an
  entry of a `[a, b]` list that holds a comma.
- An `id` is lower-case letters, digits and dashes. `code` is a path from the repository root.
  `link` is `#anchor` or a page from the pages folder (`user-guide/setup.md`).
- A `tone` is the colour of a role, the same on the whole page: `lead-1` the main path, `deep`
  its darker step, `lead-2` the way back or what is held, `accent` a third part, `muted` the rest.
- `check_docs.py` refuses a key the kind does not read, and names the line and the fix.
- A block states things, so it follows the code like any sentence: step 3 corrects it.

````markdown
```parallax
kind: flow
layout: row
selected: receive
variants: [small file, large file]
above:
  label: Configuration
  code: config/upload.yaml
  text: sets the size limit of every step
  link: user-guide/configuration.md
steps:
  - id: receive
    label: Receive
    note: POST /upload
    text: The server reads the size first.
    code: src/upload/receive.py
    fields:
      Writes: tmp/<id>.part
    link: user-guide/requests.md
  - id: chunk
    label: Split in chunks
    only: [large file]
  - id: store
    label: Store
    tone: lead-2
```
````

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

<div class="parallax-story" data-label="Step by step" data-note="sections 1 to 2" markdown>
<div class="parallax-figure" markdown>
(one flow or states block; or an inline SVG whose shapes carry data-part="<id>")
</div>
<div class="parallax-steps" markdown>

## 1) Receive {#receive data-state="raw bytes" data-caption="The request as it arrives."}

(the reasons for this step)

## 2) Store {#store data-state="on disk" data-caption="The record, written once."}

</div>
</div>

<div class="parallax-end" data-label="Summary" markdown>

## In short

What the reader now knows, in one sentence: the card's lead.

1. [Receive](#receive) ... one line per section, each a link to it.

</div>
```

- The theme draws the frame; write none of it. Each part's `data-label` (and `data-note`, a
  short line after it) stands before the part as a separator. The figure sits in a card: its
  header names the section read (`N · title`, or a heading's `data-title`) and, at the right,
  its `data-state` (where the subject is: a format, a space, a place); under the figure, the
  section's `data-caption` says what the picture shows now. A round button per `##` section
  scrolls to it. The summary is a white card; its first paragraph is the lead.
- The step being read is the last one whose top has passed the figure's middle (on a phone,
  58% down the screen). The steps are the headings with an id, and the parts of a block in the
  steps column that carry `data-step` (a `flow` with `layout: cards`): each card is a step of
  its own, `N · i of n: label` in the header.
- In an SVG figure, a shape with `data-part="<id>"` lights up while its section is read; with
  `class="px-pose"` too, it shows only then, so the figure can hold one drawing per step.
- Three parts, in this order, each with its `data-label`: overview, step by step, summary.
- Every `div` carries the `markdown` attribute, and a blank line separates it from a fenced block.
- Each section's id is the `id` of its part in the figure. `check_docs.py` fails on a section
  that names no part (a custom figure has no parts to name).
- The `Code:` line stays above the overview. The stylesheet sets the spacing; add none.

### A custom figure

When the subject moves in a way no block or `px-pose` frames can show (a shape that morphs
between steps, a body that walks), the repository writes its own figure: a script in
`docs/parallax/pages/javascripts/figures/`. It is rare: one per site, not one per page. Ask
first whether a block, or an SVG with `px-pose` frames, says it.

```html
<div class="px-custom" data-script="javascripts/figures/queue.js" role="img"
     aria-label="What the figure shows, in words.">
<p>The same, as text: the page reads without the script.</p>
</div>
```

```js
// javascripts/figures/queue.js
export default function mount(el) {
  el.replaceChildren(/* your drawing */);
  el.addEventListener("parallax:highlight", (event) => { /* event.detail: the id of the step read */ });
  el.addEventListener("parallax:play", (event) => { /* event.detail: true to play, false to pause */ });
  // While the figure moves by itself, say so: the story shows Play/Pause.
  el.dispatchEvent(new CustomEvent("parallax:moving", { detail: true, bubbles: true }));
}
```

- The theme imports the script and calls its default export with the element; the text inside
  stays when the script fails. Inside a story, the figure hears each step read.
- Honour `prefers-reduced-motion`: no tween, no motion of its own, and no `parallax:moving`.
- Take colours from the palette (`var(--px-lead-1)` in a `style`), so the dark mode follows.
- `check_docs.py` fails when the script is missing, or the `aria-label` or `role="img"` is.
- The script is the repository's own file: the plugin ships no `javascripts/figures/`, so a
  theme update leaves it alone.

A colour means one thing per picture, and a line under the picture says what. A picture states
things, so it follows the code like any sentence: step 3 corrects a stale label, arrow or
`aria-label`. A new page goes where the story needs it in the nav. The page after it gets its
opening rewritten to pick up from the new page; the new page's `description` fills the band of
the page before it.
