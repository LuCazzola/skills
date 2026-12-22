# Changelog

What changed in each release, newest first. `/parallax:init` reads this file when it updates a repository that already has the docs.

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
