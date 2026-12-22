# user-guide

Two runs, both with only `parallax:init` and `parallax:sync` as writing instructions.

**Whole guide.** Fixture: this repo, with `templates/docs/parallax/` imagined as copied to
`docs/parallax/`. Prompt: carry out step 4.5 of `parallax:init` for the User Guide only.

Pass: the index is the home chapter: what kind of thing the project is, in its owner's word; why
it exists; one picture of how the parts connect; one line per chapter. The nav follows the
reading order; every page that describes steps, branches, states or parts has a picture, and no
part of a picture covers another; every page opens by picking up from the page before it and has
a `description` with the question it answers. No page reads as a tutorial or lists "where your
picture may differ"; each states values, conditions and limits. Detail survives the shape: the page on
`hooks/check_sync.py` states, each with its value or condition, that a commit followed by a
checkout in one turn is not reported, that a session idle past `STALE_S` reports nothing for its
next turn, and that a failing hook looks the same as a turn with no changes.

**New page in an existing guide.** Fixture: a repo whose User Guide has sections and one
subsystem with no page. Prompt: step 4 of `parallax:sync` for that subsystem.

Pass: the page sits inside the chapter it belongs to, with the sections kept; it has the five
parts; the page after it has its opening rewritten to include it;
no other prose changes. A picture of a value over time is an inline SVG with
`class="parallax-fig"`, an `aria-label`, and no path sampled point by point.

**Style.** Fixture: the result of the first run, with `user_guide_style = "ste100"`. Pass:
`check_docs.py --style` lists no sentence; each page opens with what its subject is and why it
exists; a repository word is explained where it first appears and the guide has no glossary page;
each mechanism has at least one example a reader can check without knowing a file name.

**Blocks and stories.** Fixture: a repository whose main path is a pipeline of four steps with two
modes, and a `scripts/` file that renders a picture. Run `/parallax:sync` for a new page on the
pipeline. Pass: the page is a story (overview with "In short", step by step, summary); its figure
is one `flow` block with the two modes as `variants`; each section id is a step id; the picture is
a `media` block that names the script; `check_docs.py` and the strict build pass. Fail: a mermaid
flowchart in its place, a hand-drawn picture, or a section the figure has no part for.

Baseline without the "Writing the User Guide" section: one diagram in a guide of 13 to 16
pages, and no page says where it sits or where to go next.
