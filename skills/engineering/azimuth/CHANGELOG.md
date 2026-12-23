# Changelog

What changed in each release, newest first. `/azimuth:init` reads this file when it updates a repository where azimuth is already installed.

## 0.1.4 (Unreleased)

**New**

- `check.py` warns when the tests have more than half as many lines as the code. The warning gives the ratio, the limit and the three largest test files. It never fails a check. The new file `tools/count_tests.py` does the count: take it together with `check.py`.
- `max_test_ratio` under `[checks]` in `azimuth.toml` is the limit. The default is 0.5, also when the key is missing. 0 switches the warning off.
- Rule T7: each test catches a mistake that no other test catches. The size of the tests is a signal, not a target.

## 0.1.3 (2026-12-21)

**Fixed**

- The README shows the work states as a still picture (`assets/work-states.svg`), not an interactive chart. It states each state, how `blocked` ends, and every installed file. Its tables fill the page.
- An update names the files left old at the last update (`behind`) in their own list.

## 0.1.2 (2026-12-21)

**Fixed**

- After `compare.py --stamp`, a file left old was called `yours`, and a later template change made it `changed`. Now the comparison looks in every release. A file left old at the last update is `behind`: named in one line, offered again only when the template changes.
- `[update] declined` also takes a configuration key. A key that only a declined script reads (`rules.tests` for `check_rules.py`) is no longer listed as missing at each update.
- With pulsar installed, `init` gives the same order as pulsar's changelog: `pulsar pause`, `pulsar install` from the updated plugin, this update, then `/pulsar:init` after the merge.

## 0.1.1 (2026-12-21)

Faults found when the first repository moved from meridian to azimuth.

**Changed, and needs a step on update**

- `open_ticket.py` now holds the filing gate itself. When `[tickets] auto_file_issues` says to ask first (the default on a repository that is not private), it opens no issue without `--approved`. Pass that flag after a person's yes. A session with nobody to ask files an idea. `edit_ticket.py` does the same when it raises an idea to an issue.
- `check_rules.py` fails on a row that says only `Test` or `Lint`. Put the test or the lint rule in backticks after the word, or say `Judgement` until one exists. Rows L3 and L4 of the template now say `Judgement`.

**Fixed**

- After `compare.py --stamp`, the next comparison counts from the recorded version. It took every release before, so it asked again about rows and files already decided.
- A rule of your own under an ID that azimuth later used is `taken`, also when azimuth's row changed between releases. It was `changed`, as if the two were versions of one rule.
- `compare.py --rename` leaves the tools and the hook working: it replaces each template nobody changed in the same step.
- `--rename` no longer edits the files of other plugins in `.skills/`. Their own update handles them.
- `--rename` ends with a list of the lines that still say "meridian".

**New**

- `[update] declined` in `azimuth.toml` lists the templates (by path) and the rule IDs you left out on purpose. The comparison reports them as `declined`, and an update does not offer them again.
- `init` says at the start how its change reaches the default branch, and works on a branch.
- An update asks in small groups (files, rules, configuration and labels), and shows only what needs a decision.
- An update renames or deletes a label only after the merge. Before it, the tools on the default branch still ask for the old name.
- In a repository with pulsar, `init` says at the start who pushes the branch (pulsar's guard protects files that `init` changes) and tells you to pause pulsar and to run `/pulsar:init` next.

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
