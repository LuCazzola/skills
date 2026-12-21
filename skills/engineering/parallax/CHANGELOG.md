# Changelog

What changed in each release, newest first. `/parallax:init` reads this file when it updates a repository that already has the docs.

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
