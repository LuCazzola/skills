# Changelog

What changed in each release, newest first. `/parallax:init` reads this file when it updates a repository that already has the docs.

## 0.1.11 (2026-12-23)

**Security**

- In a session of a scheduled agent, the sync hook does nothing. Before, it ran git outside the agent's sandbox, in the folder that the session named. A steered agent could make a repository there whose settings name a program, and git started it as you.

**Fixed**

- `publish.py` finds a phrase of `forbidden` that wraps over two lines.

## 0.1.10 (2026-12-23)

**Fixed**

- The explorer finds CodeGraph in its own folder, `~/.codegraph/current/bin`, when `PATH` does not have it. So a sandbox needs to open only `~/.codegraph`, for reading.

## 0.1.9 (2026-12-23)

**Changed**

- `publish.py --setup` does more: after one yes it adds the deploy key to the public repository through `gh`, takes out the key of an earlier setup, and switches GitHub Pages on. It needs a login that is an admin of that repository. It first looks whether the organisation blocks deploy keys, and names the setting; then it makes no key. `--setup --local` switches Pages on only.
- The command that installs CodeGraph needs no Node: it is the tool's own installer at the pinned version, for Linux and macOS.
- `publish.py` and `explorer.py` are shorter. Their settings and commands are the same.

**Fixed**

- The leak check took a name of the repository's own code (`package.module.Class.local`) for an internal host, and a decorator after an escaped new line in `search.json` for an e-mail address.

## 0.1.8 (2026-12-23)

**New**

- Agents can find code with an established code graph. Optional, and off until `parallax.toml` has an `[explorer]` table: `python3 docs/parallax/tools/explorer.py --setup` writes it, and a pointer for agents in `CLAUDE.md`. CodeGraph is the first tool; one file in `tools/explorers/` is one tool.
- Parallax does not install the tool: it shows the one command. `explorer.py` holds the rules: one pinned version, telemetry that the tool reports as off, an index that git ignores, and a refresh before each question. The Stop and SessionStart hook also refreshes an index that exists.
- `check_docs.py` checks the `[explorer]` table, the pointer, and that no server in `.mcp.json` sends the tool's telemetry. It needs no tool installed.
- With an explorer, `parallax:sync`, `parallax:dive` and `parallax:init` ask for no map of the code. The check asked for none before either. Nothing is removed from a repository that has one.

## 0.1.7 (2026-12-23)

**New**

- The built site can go to another repository, one that is public and holds the site only, while the pages stay in a private one. Off until `parallax.toml` has a `[publish]` table; the template shows it as a comment, which `compare.py` does not list.
- `tools/publish.py` builds, checks the built site for leaks, copies, commits and pushes. It needs only Python and git. `--check` pushes nothing; `--setup` makes a deploy key for that one repository, stores the private half as the project's Actions secret, and prints the steps that are left; `--setup --local` prints the steps for a push with your own login.
- The leak check stops the copy for: known key formats, private keys, passwords in URLs, e-mail addresses, home paths, internal hosts, private IP addresses, source maps, files that are no site files, and the project's own forbidden words. An exception needs a reason. Links into the project's own repository give a warning.
- `.github/workflows/docs-publish.yml` does the same in GitHub Actions. It is optional: one job, only for a change to the site.

## 0.1.6 (2026-12-22)

**Changed, and needs a step on update**

- The site opens in the light scheme, whatever the reader's system prefers; the switch keeps the reader's choice. In `mkdocs.yml`, remove the two `media:` lines under `palette:` (`compare.py` lists no line to remove).

**Fixed**

- A folded section of the menu, such as the Agent Guide or the API, could not be clicked: the theme lets no click through a section's title. Its title is now a link to its first page.
- A folded section no longer opens for a moment while a page loads: the stylesheet folds it before the script runs.
- A comment in `check_docs.py` is three lines, not four.

## 0.1.5 (2026-12-22)

**Changed, and needs a step on update**

- The site builds with Zensical, the successor of MkDocs Material, from the same `mkdocs.yml`. `requirements.txt` pins Zensical and no longer MkDocs or Material. `serve.py` runs it; Zensical has no `-d`, so `serve.py --build -d <dir>` moves the built site there, and CI keeps working.
- Zensical runs no MkDocs hooks. `tools/ideas.py` now writes `pages/ideas.md` before each build, from `serve.py`; the page is git-ignored and marked as generated. Remove the `hooks:` lines from `mkdocs.yml` and delete the committed `pages/ideas.md` (`compare.py` names neither).
- The menu no longer lists the start page (`index.md`): it is where agents start, and the logo leads to it. Remove `- Home: index.md` from the nav in `mkdocs.yml`; `compare.py` does not list a line to remove.
- The start page is one narrow column: the logo, the title, one short paragraph (what the repository is, what it does, who the docs are for), a short list of the key features it aims for by design, the map of these docs, and last the code-is-the-oracle note, drawn small. Move the oracle section under the map; the template's comments say what each part holds.
- Every User Guide page carries `data-kicker` on its `##` titles, or is told as a story: the kicker is what lays a page out as a chapter. `check_docs.py` fails a page without one.
- A section title sets its box with `data-box`, not `data-tone`: `tone` now means only a colour inside a block. `check_docs.py` names each title to change.
- A flow no longer reads `direction`: write `layout: down`. The kind `layout` is gone: write `cells`. `tabs` no longer has `layout: side`: a choice between ways is a `choices` block.
- `palette.css` has eight more colours: the chapter's text, small labels, the page ground, the lines and card edges, and the dark band. Copy them from the template into a palette made by an earlier release; `compare.py` does not list them.

**New**

- The site has the look of a designed page, from plain Markdown. Every page shares one frame: a fixed menu that scrolls on its own, with search, the light and dark switch, and the repository at its foot; no top bar on a wide screen; the page ground; the credit line. A chapter has a large title with its `Code:` line, its opening figure in a dark band or a white card, each section as a row of text and figure card with the sides taking turns, and a "Next chapter" band. The Agent Guide and the API stay plain text, with their list of titles.
- Eleven block kinds, each one module: a script, a stylesheet, a check and a reference. New: `cards` (parts with their choices as chips, as a grid, a list or a stack; the chapters from the menu), `choices` (groups of options that change a live command), `cells` (rows of cells in named groups, formed step by step under a slider), `status` (checks and their state, in one mode or several), `matrix` (a small table that shades its numbers or colours its words). `flow` draws six layouts: `row`, `down`, `cards`, `ring`, `two-way` and `tree`. `plot` draws a number line, `compare` takes drawings, and `tabs` marks the lines a tab changes and can show facts.
- A story keeps one figure in view: the section and the card being read light it, and a heading's `data-state` and `data-caption` set its tag and caption. A figure that no block can draw is a custom figure: `<div class="px-custom" data-script="javascripts/figures/<name>.js">`, one script of the repository's own, with a text fallback. `check_docs.py` checks the script, the role and the label.
- The Ideas page is one `cards` block that `tools/ideas.py` writes: a filter by folder, each idea cut at 240 characters with a button to read it all, and old `#idea-<id>` links still open their card.
- `check_docs.py` checks a page's own layout: an attribute list that Markdown shows as text, the values of `data-figure`, `data-box` and `data-kicker`, a `px-` class the theme does not offer, and a `Code:` line under a section.
- `parallax:sync` keeps the writing rules and the page settings; each block kind has its reference in `skills/sync/blocks/<kind>.md`, read only when a page uses that kind.
- Drawings have an ink colour, text classes for the code face, bold and small labels, and frames that play in turn (`data-play`). Code blocks in a chapter are dark.

**Fixed**

- The stylesheet named Material's font variables, which Zensical does not define, so headings fell back to the body face.
- A row of cards in the dark band that wraps keeps every card at one width.

## 0.1.4 (2026-12-22)

**Changed, and needs a decision on update**

- The User Guide narrates the project: what it is, why it exists, its parts, chapter after chapter, with pictures. It is not a tutorial and not a list of hints; it stays exact, with values, conditions and limits. `parallax:sync` holds the new rules, and the update lists the pages that fall short.
- The guide opens with a home chapter: the logo, what kind of thing the project is, why it exists, one picture of how its parts connect, and the chapters with their questions.
- A page ends with no closing link. Its `description` in the front matter holds the question it answers, and the "Next chapter" band of the page before shows it.

**Changed, and needs a step on update**

- The site has a new look. The menu stays on the left and opens with the logo. The page you read is a filled row. A band across the whole width at the foot of each page names the next page. Add the lines `compare.py` lists for `mkdocs.yml` (`custom_dir`, `hooks`, `primary: custom`, `palette.css`).
- The User Guide's pages are numbered chapters: a number before each in the menu and "Chapter N" over its title, from `javascripts/parallax.js`. The header is a quiet white bar. Remove `navigation.indexes` from `mkdocs.yml` and give the guide's index a title in the nav (`What <project> is: user-guide/index.md`), so the home chapter is chapter 1 and not the section's label; `compare.py` does not list a line to remove.
- A page of the User Guide has a few means of its own, in Markdown: `{ .px-logo }`, `{ .px-lead }`, `data-kicker` on a section title, grid cards and `hide: [toc]`.
- The colours come from `stylesheets/palette.css`, filled from the logo: its colours lead, with a deeper step, a tint, the ink and one accent. `check_docs.py` fails when a colour that holds text has less than 4.5:1 on its ground.

**New**

- With azimuth, an Ideas page between the User Guide and the Agent Guide. `tools/ideas.py` fills it from `.skills/azimuth/tickets/ideas.md` at each build, one card per idea, and the menu shows the count. The page filters the ideas by folder.
- Two picture rules: no part covers another, and the shape follows the structure (a source with branches is a tree that goes down).

**Fixed**

- `check_docs.py` took a top-level folder that git ignores for a path in a page. It now asks git, as it does for every other path.
- `compare.py` missed a line that the template has twice, such as `type: module` under `extra_javascript`.

## 0.1.3 (2026-12-21)

**Fixed**

- The README says that the hook stays silent when the docs changed in the same commit as the code, has a Status line, and its tables fill the page.
- An update names the files left old at the last update (`behind`) in one more line.

## 0.1.2 (2026-12-21)

**Fixed**

- After `compare.py --stamp`, a file left old was called `yours`, and a later template change made it `changed`. Now the comparison looks in every release. A file left old at the last update is `behind`: named in one line, offered again only when the template changes.
- The Stop hook asked for a sync already done. Docs edited in one turn and committed with the code in a later turn did not count, and a file that the commit made tracked counted as new code. Now a commit with docs in it is a commit whose docs moved with its code.

## 0.1.1 (2026-12-21)

**Fixed**

- After `compare.py --stamp`, the next comparison counts from the recorded version. It took every release before, so it asked again about files already decided.

## 0.1.0 (2026-12-21)

The first release from the single repository, `LuCazzola/skills`. The version numbers of the three plugins restart here.

**Changed, and needs a step on update**

- Install from the new marketplace: `/plugin marketplace add LuCazzola/skills`, then `/plugin install parallax@lucazzola`. Remove the plugin installed from the old repository.
- The plugin meridian is now named azimuth. `gap` and `dive` file what they find through `.skills/azimuth/`. A repository still set up as meridian is moved by `/azimuth:init`; until then they report to you and file nothing.
- A repository set up before this release updates as before: `/parallax:init` compares it with every earlier template.

## Before the single repository

These releases came from the plugin's own repository, under the numbers shown.

### 0.7.0 (2026-12-20)

From the first repository that ran parallax with scheduled agents.

**Changed, and needs a decision on update**

- The sync hook takes less for code. A new file git does not track counts only under a source root, so a working note at the top of the working copy asks for no sync. `code = [...]` in `parallax.toml` names the code paths outright.
- `check_docs.py` accepts a file name or a path only when a clean clone would hold it: a tracked file, or a new file git does not ignore. A page that names a git-ignored file now fails locally as it did in CI.
- `check_docs.py` checks each ` ```parallax ` block and each story. `tools/blocks.py` is a new file beside it; a repository that copies the tools must copy both.

**New**

- User Guide blocks a reader can use: `flow`, `states`, `plot`, `compare`, `tabs`, `media`, declared in YAML and drawn by `javascripts/parallax.js` with no library. A page about a sequence is told as a story with a figure that stays in view. `mkdocs.yml` needs the `parallax` fence and the script entry.
- A clip or picture in the User Guide names the repository script that makes it. The docs check fails when the script changed after the file.
- A writing style for the User Guide, chosen at init: `user_guide_style = "ste100"` in `parallax.toml`. `check_docs.py --style` lists sentences over 20 words; pages not yet rewritten sit under `style_pending`.
- `/parallax:init` on a repository that has the docs compares the installed files with the templates (`scripts/compare.py`) and applies only what the user accepts. `parallax.toml` records `version`.

**Fixed**

- The Stop hook says nothing when the docs moved together with the code, and nothing at all in an unattended session (a scheduled agent, a headless run): its reminder no longer becomes the session's last message.
- `serve.py` keeps uv's tool folder in `docs/parallax/.uv-tools` unless `UV_TOOL_DIR` is set, so a sandboxed build writes nothing outside the repository but uv's cache.
- `ruff` is among the docs pins: API pages show formatted signatures, and the build log has no formatter message.
