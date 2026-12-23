# CLAUDE.md

parallax is a Claude Code plugin: documentation that follows the code. Its rule is "the code is
the oracle, docs follow, and neither implies correctness". It installs a docs site into a target
repository (`docs/parallax/`) and keeps it in step with the code through skills and a hook.

## Commands

- `python3 -m unittest discover -s test` runs the unit tests.
- `bash test/test_templates.sh` fills the templates into a throwaway repository and runs the docs
  check and a strict build in Docker.
- `python3 scripts/compare.py --record` stores this version's template hashes in
  `templates.lock.json`. Run it after any change under `templates/`, after the version is raised;
  `test_compare.py` fails until you do.
- `claude --plugin-dir .` loads the plugin locally; skills appear as `/parallax:<skill>`.

## Architecture in short

- Skills: `init` (setup and update), `sync` (docs follow a code change; holds the writing rules
  of the User Guide; `skills/sync/blocks/<kind>.md` is the reference of each block kind), `dive` (whether docs and code agree on something wrong), `gap` (when a
  person's picture differs). `agents/diver.md` reads code for `dive`.
- `hooks/check_sync.py` is the Stop hook: it asks for a sync when code changed without docs.
- `templates/docs/parallax/` is what lands in a repository. Its `tools/` hold the checks
  (`check_docs.py`, `blocks.py`), the preview and build (`serve.py`, which runs Zensical), `ideas.py`, which writes the Ideas page before each build, and `publish.py`,
  which checks the built site for leaks and pushes it to another repository. `explorer.py` connects
  agents to a code graph; `explorers/<tool>.py` is the one file that knows a tool.
- The look lives in the templates, not in pages: `overrides/partials/footer.html` (the next-page
  band), `stylesheets/palette.css` (colours from the logo; init fills it), `stylesheets/extra.css`
  and `javascripts/parallax.js` (the blocks, stories and the Ideas filter).
- `scripts/compare.py` is the update path. A file the user changed is never overwritten unseen.

## Rules

- Render the site and look at it before you hand over a change to the look or to a picture:
  build with `test/test_templates.sh` or `serve.py --build`, then take a screenshot.
- A rule a page must follow names what checks it (`check_docs.py`), or says that a person checks it.
- The text a person reads is short, in the manner of ASD-STE100.
