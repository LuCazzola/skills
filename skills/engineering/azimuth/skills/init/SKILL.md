---
name: init
description: Set up azimuth in this repository - development rules, checks, tickets and work states.
disable-model-invocation: true
---

Install azimuth in the current git repository. Templates are in `${CLAUDE_PLUGIN_ROOT}/templates`. Everything written to the repository is in English.

If `.skills/azimuth/azimuth.toml` exists, azimuth is installed: this is an update. Do "Update" at the end of this file instead of steps 1 to 9. If `.skills/meridian/meridian.toml` exists instead, the repository was set up under the plugin's earlier name, meridian. Say so, and on a yes run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/compare.py" --rename`. In one step it moves the folder to `.skills/azimuth/`, corrects the old name in the repository's own files, and replaces each template nobody changed, so the tools and the hook work as soon as it ends. It leaves the files of the other plugins in `.skills/` alone, and it ends with a list of the lines that still say "meridian": go through that list with the user. Show `git status --short`, then update. With a still older `.meridian/`, run `git mv .meridian .skills/meridian` first.

Say at the start how the change reaches the default branch: you work on a branch (`feat/azimuth-setup`, or `feat/azimuth-update`), commit there at the end, and open a pull request when the user wants one. Never commit this work on the default branch.

When `.skills/pulsar/` exists, say two more things before any other work, for a setup and for an update:

- **The push and the merge.** This work changes files that pulsar protects (`CLAUDE.md`, `.github/`, `.githooks/`). An older pulsar guard refuses the push of such a branch; then the user pushes it, or restarts Claude Code with `PULSAR_HUMAN=1`. The merge needs the status `pulsar/review`, and a paused pulsar posts none: the user approves with `pulsar approve <pr>`. Say both now, not at the end.
- **Pause, then update pulsar.** An update here can add a work state or move a file that the installed pulsar agents do not know yet (`blocked` is one: an older planner never releases a blocked issue). Give the user the order that pulsar's changelog gives: `pulsar pause`; then `pulsar install` from the updated pulsar plugin, because the runner must know where azimuth's files are; then this update; then `/pulsar:init` when this update is on the default branch.

azimuth keeps its files in `.skills/azimuth/`. `.skills/` is the one folder the plugins of this set share, so a repository gets one folder for all of them.

## 1. Inspect

Read before asking anything: the languages and package layout, the linter and its config, the test runner and any tiers or markers, CI workflows, git hooks (`core.hooksPath`, `.githooks/`, a pre-commit config), issue and pull-request templates, `CLAUDE.md` and `AGENTS.md`, and the last thirty commit subjects and branch names.

Done when you can say, for each default rule in `templates/azimuth/RULES.md`, which of these holds:

- **Already here**: the repository follows it, and you can name the evidence and what enforces it.
- **Fits**: not followed yet, and nothing stands in the way.
- **Does not fit**: say why.

## 2. Agree on the rules

Show one table: rule ID, rule, your verdict, and the enforcement you found or propose. Then ask the user to keep, edit or drop each; install nothing they did not accept. For T5, ask which kinds of test file the repository accepts.

Rules already written as prose in `CLAUDE.md` or `AGENTS.md` move into `RULES.md` in its format, under "Project rules" when they are specific to this repository. A rule lives in one place: replace the prose with the azimuth block from `templates/CLAUDE-stub.md`.

Offer to raise a rule's enforcement where it is cheap: a lint rule to select, a line for the pull-request template. Build only what the user accepts.

## 3. Agree on the checks

Fill `[checks]` in `azimuth.toml`: `fast` holds what takes seconds (lint, a docs check), `full` the test suite as CI runs it. `python3 .skills/azimuth/tools/check_rules.py` belongs in `fast`: it fails when a rule row names nothing that enforces it or cites a test that does not exist. Set `[rules] tests` to where the tests live, and `rule_tests` to the file of repository-rule tests when there is one: every test in it must then be cited by a rule. `max_test_ratio` is the limit above which `check.py` warns about the size of the tests; keep the default unless the user wants another. When `docs/parallax/parallax.toml` exists:

- `python3 docs/parallax/tools/check_docs.py` belongs in `fast`.
- The strict docs build, `python3 docs/parallax/tools/serve.py --build`, belongs in `full`. Through `uvx` the build writes a tool folder. When `docs/parallax/tools/serve.py` does not set `UV_TOOL_DIR` itself (`grep -c UV_TOOL_DIR docs/parallax/tools/serve.py` prints 0), write the check as `UV_TOOL_DIR="$PWD/<a folder git ignores>/uv-tools" python3 docs/parallax/tools/serve.py --build`. A sandboxed session then needs no write access to `~/.local/share/uv/tools`, where other projects' tools live.

## 4. Agree on the ticket gate

`[tickets] auto_file_issues` decides when a session files a GitHub issue without asking. Run `gh repo view --json visibility`, then ask it as a question; do not leave the default in silently. Give this table, with the row for this repository's visibility marked:

| Value | In a session with a person | In an unattended session (a scheduled agent) |
|---|---|---|
| `always` | Files the issue | Files the issue. On a public repository, paths and behaviour are published with nobody reading them first |
| `private` (default) | Private repository: files. Public: shows the draft and asks | Private repository: files the issue. Public: nobody can answer, so it files an idea, and no issue appears |
| `never` | Shows the draft and asks | Files an idea, and no issue appears |

Say the consequence plainly: where the gate asks first, scheduled agents open no issues by themselves, and what they notice lands in the ideas table until a person or a triage moves it. A user who runs scheduled agents on a public repository and wants their findings as issues chooses `always`.

## 5. Install

1. Copy `templates/azimuth/` to `.skills/azimuth/`. Set `source_roots` to the package roots you found, and `[tickets] auto_file_issues` to the agreed value. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/compare.py" --stamp`: it records the plugin version in `azimuth.toml`, so a later run can tell what is new.
2. Write the agreed `RULES.md`.
3. Hooks: with no hook setup present, copy `templates/githooks/pre-push` to `.githooks/` and ask before running `git config core.hooksPath .githooks`. With one present, add `python3 .skills/azimuth/tools/check.py` to it instead.
4. Copy the issue and pull-request templates into `.github/`, merging with existing ones.
5. Put the block from `templates/CLAUDE-stub.md` in `CLAUDE.md` (and `AGENTS.md` if the repository keeps one), between its markers.
6. Point CI at `python3 .skills/azimuth/tools/check.py --full` where the workflow is simple enough to change safely; otherwise list the commands CI and `azimuth.toml` must keep in common.

Done when `python3 .skills/azimuth/tools/check.py --list` prints the agreed fast checks and `python3 .skills/azimuth/tools/check.py` passes, or you can name the check that fails and why.

## 6. Labels

With `gh` available, create the priority labels (`Prio:CRITICAL`, `Prio:HIGH`, `Prio:WANTED`, `Prio:MINOR`) and one label per work state, named as `[labels]` in `azimuth.toml` says (the label of `ready-for-human` is `needs-human` by default). Where the repository already uses other names for a state, map to them in `[labels]` and create nothing. Ask first on a public repository.

A state has one label. Run `python3 .skills/azimuth/tools/set_state.py --stray`: it lists each label of the repository that means a work state under a name `[labels]` does not use (for example a literal `ready-for-human` beside `needs-human`). For each, say which issues carry it, move those issues with `set_state.py` to the state they are in, and offer to delete the label (`gh label delete <name> --yes`). Delete nothing without a yes.

## 7. Open issues

An issue with no priority label or no work state is invisible to the triage and to anything that plans from the labels. So a repository that already has open issues gets them into azimuth's notation here.

1. Read every open issue: `gh issue list --state open --limit 500 --json number,title,body,labels,milestone,comments`.
2. For each issue, propose only what is missing:
   - **One priority label** (`Prio:CRITICAL`, `Prio:HIGH`, `Prio:WANTED` or `Prio:MINOR`), chosen from the issue's text by the definitions in `.skills/azimuth/tickets/README.md`. An issue with two keeps the higher one.
   - **One work state.** `needs-triage` when you are unsure. `blocked` when a comment says the issue waits for another open issue. Never `ready-for-agent` without the user's yes for that issue.
   - **The body sections** (`**Where:**`, `### Observed`, `### Reproduce`, `### Suspected cause`), only when each can be read from the issue as written. Otherwise the body stays as it is and the issue gets `needs-triage`.
3. Show the whole proposal as one table: issue, title, labels to add, labels to remove, body rewritten or not. The user may strike rows. Apply nothing before a yes.
4. Apply it: a priority label with `gh issue edit <n> --add-label … --remove-label …`, a body with `gh issue edit <n> --body-file <file>`, and a work state only with `python3 .skills/azimuth/tools/set_state.py` (for `blocked`, with `--blocked-by`).

**Goal labels.** The milestone alone says which goal an issue serves. A label that repeats a milestone (the same name, or a number that follows the milestones, such as `goal-2` beside milestone 2) is a second place for the same fact. List each such label with its issues. In the same table, propose to set the milestone on every issue that carries the label and has no milestone, to name the issues where label and milestone disagree and ask which is right, and then to delete the label (`gh label delete <name> --yes`). Create no goal label yourself.

Done when `gh issue list --state open --json number,labels` shows one priority label and one work state on every open issue the user did not strike.

## 8. Tickets from parallax

When `docs/parallax/tools/open_ticket.py` exists, the repository holds tickets set up by an older parallax. Offer to move them:

1. Move every row of `docs/parallax/pages/tickets/ideas.md` into `.skills/azimuth/tickets/ideas.md`, IDs unchanged.
2. Remove `open_ticket.py`, `edit_ticket.py` and `close_ticket.py` from `docs/parallax/tools/`.
3. Replace the two parallax ticket pages with one line pointing to `.skills/azimuth/tickets/`, and fix references to `parallax:ticket` in `CLAUDE.md`.
4. Run `python3 docs/parallax/tools/check_docs.py` and fix what it reports.

GitHub issues need no migration: the labels and body format are the same.

## 9. Report

List what was installed, each rule with its enforcement, and the rules left at "Judgement" that would be cheap to enforce.

## Update

For a repository where azimuth is already installed. Nothing is replaced without a yes, and a file the user changed is never overwritten unseen.

Ask in small groups, one message for each: the files (step 2), then the rules (step 3), then the configuration and the labels (step 4). Each message holds only what needs a decision, with your recommendation first. What needs none (`same`, `yours`, `data`, `declined`) is a count, never a list. One long message with every decision is not read.

1. **Compare.** Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/compare.py"`, and read `${CLAUDE_PLUGIN_ROOT}/CHANGELOG.md` from the installed version up. Tell the user the installed version and the plugin's, then what is new in a few lines, then these lists:
   - **The same**: a count.
   - **Changed by the user**: `yours` (the template did not change: it stays) and `changed` (the template changed too).
   - **New or changed in the templates**: `new` and `update` (the user never touched these).
   - **Left old at the last update**: `behind`, in one line with the paths. Nobody changed these, and the template did not change since. Replace one only on a yes.
   - **Left out on purpose**: `declined`, a count. Do not offer these.
2. **Files.** Offer `new` and `update` together; on a yes, `compare.py --apply <path> …`. For a `new` file the user does not want, add its path to `[update] declined` in `azimuth.toml`. For each `changed` file show `compare.py --diff <path>` and let the user take the template, keep theirs, or merge the two by hand. `yours` and `data` stay.
3. **Rules.** `RULES.md` is the user's, so it is compared row by row. For each row marked `update`, `new` or `changed`, show the installed row and the template's row together and replace or add it only on a yes. A row marked `taken` is a new rule of azimuth whose ID the user gave to a rule of their own: on a yes, give the user's rule the next free ID, change every mention of the old one, and add azimuth's row. A rule the user dropped on purpose shows as `new`: ask once, and if they say so leave it out and add its ID to `[update] declined` in `azimuth.toml`. The report then says `declined`, and no later update asks again.
4. **Configuration.** Add each key that `azimuth.toml` lacks, with the template's default and comment. A key that only a declined script reads (`rules.tests` and `rules.rule_tests` belong to `check_rules.py`) is not offered: add its name to `[update] declined`, and the report stops listing it. Then the labels on GitHub, each after a yes. A label changes on GitHub at once, and the file that names it changes only at the merge. So create labels now, and rename or delete a label only when this update is on the default branch (step 8): until then the tools on the default branch still ask for the old name.
   - **A renamed default.** When `[labels]` maps `ready-for-human` to another name than `needs-human`, offer the rename. `gh api -X PATCH "repos/{owner}/{repo}/labels/<old name>" -f new_name=needs-human` renames the label and keeps it on its issues; then change the `[labels]` line. A user who keeps their own name keeps it.
   - **New labels.** Create what is missing: `Prio:HIGH`, and the label of each state added since (`blocked`).
   - **Stray labels**, as step 6 describes.
5. **Checks.** Offer `python3 .skills/azimuth/tools/check_rules.py` for the fast checks when it is not there and not `declined`, and the docs-build form of step 3.
6. **What the first setup did not do.** Do step 4 when `auto_file_issues` was never asked as a question (every install made as meridian), and step 7 again for the issues opened since the last run.
7. **Finish.** `python3 .skills/azimuth/tools/check.py` passes, or you name the check that fails and why. Then run `compare.py --stamp`, commit on the branch, and report what was replaced, what was kept and what is left open. Name what waits for the merge.
8. **After the merge.** Rename and delete the labels agreed in step 4. If the session ends before the merge, give the user the exact commands to run then.
