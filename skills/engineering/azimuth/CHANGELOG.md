# Changelog

What changed in each release, newest first. `/azimuth:init` reads this file when it updates a repository where azimuth is already installed.

## 0.1.0 (2026-12-21)

The first release from the single repository, `LuCazzola/skills`. The version numbers of the three plugins restart here.

**Changed, and needs a step on update**

- Install from the new marketplace: `/plugin marketplace add LuCazzola/skills`, then `/plugin install azimuth@lucazzola`. Remove the plugin installed from the old repository.
- The plugin is now named azimuth. It was meridian before.
- The skills are `/azimuth:init`, `/azimuth:rule`, `/azimuth:ticket` and `/azimuth:triage`. The files are in `.skills/azimuth/`, and the marker file is `azimuth.toml`.
- A repository set up as meridian is moved by `init`: it runs `compare.py --rename`, which moves the folder and corrects the old name in the repository's own files (the check commands, CI, `CLAUDE.md`). Files nobody changed are then replaced by the normal update.
- A repository set up before this release updates as before: `/azimuth:init` compares it with every earlier template.

## Before the single repository

These releases came from the plugin's own repository, under the numbers shown.

### 0.2.0 (2026-12-20)

From the first repository that ran azimuth with scheduled agents.

**Changed, and needs a decision on update**

- The default label of the state `ready-for-human` is `needs-human`. A repository that maps the state to another name keeps it until the user accepts the rename.
- Rule D4 no longer says "stop and ask". A session asks the human only for what only the human can give, and decides the rest itself.
- `close_ticket.py` closes an issue as `not planned` by default; `--reason completed` must be asked for.
- `edit_ticket.py --verified` no longer removes `needs-triage` by itself. `--state <state>` moves the issue to the state the triage reached.

**New**

- A priority tier `Prio:HIGH`, between `Prio:CRITICAL` and `Prio:WANTED`.
- A work state `blocked`: `set_state.py <n> blocked --blocked-by <m>`, and `set_state.py --unblock`.
- `tools/check_rules.py` and rule L5: the rule table stays true to its checks.
- `open_ticket.py` opens no duplicate issue; `--new` overrides.
- `init` asks how issues are filed and says what each answer does to scheduled agents.
- `init` gives every open issue a priority and a work state, and folds goal labels into milestones.
- `init` on an installed repository compares it with the templates and applies only what the user accepts. `azimuth.toml` records the version.

**Fixed**

- `set_state.py` removes every state label it knows, so an issue never shows two states. `set_state.py --stray` lists labels that mean a state under another name.
- The docs-build check that `init` writes needs no shared uv tool folder.

### 0.1.0 (2026-12-20)

First release: rules that name what enforces them, the check script, tickets and work states.
