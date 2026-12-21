---
name: triage
description: Use in a repo with .skills/azimuth/azimuth.toml to move issues between work states - reproduce a needs-triage issue, ask for missing information, write acceptance checks, mark an issue ready for an agent or for a human.
argument-hint: "[issue number]"
---

# Triage

Only for a repo with `.skills/azimuth/azimuth.toml`. The states and their meaning are in `.skills/azimuth/tickets/README.md`; move an issue only with `python3 .skills/azimuth/tools/set_state.py`.

With an issue number in `$ARGUMENTS`, triage that issue. Without one, take open issues in this order: `needs-triage` by priority tier (`Prio:CRITICAL`, `Prio:HIGH`, `Prio:WANTED`, `Prio:MINOR`), then issues with no work state, oldest first.

First run `python3 .skills/azimuth/tools/set_state.py --unblock`: it moves each `blocked` issue whose blockers are all closed back into the queue, and prints what it moved.

For each issue, reach exactly one outcome:

| What you find | Outcome |
|---|---|
| It reproduces: a failing test, or a command and its output | Continue down this table, and move it with `edit_ticket.py <#N> --verified "<evidence>" --state <state>`: the evidence and the new state go together, so the issue is never without a state |
| It does not reproduce after a real attempt | `close_ticket.py <#N> --comment` with what you ran and saw (it closes as `not planned`) |
| You cannot tell without a fact only the reporter has | `needs-info`, with the one question |
| It waits for something another issue can deliver (a missing tool, missing data, a failing check) | `set_state.py <#N> blocked --blocked-by <#M>`, opening `#M` first when no issue covers the blocker |
| It needs what only a person can give: a decision that is theirs, a secret, hardware | `ready-for-human`, with what is needed |
| It is clear what to build and how to check it | Write "Acceptance checks" into the issue body, then `ready-for-agent` |
| It is not worth doing | `wontfix`, with the reason |

An issue is `ready-for-agent` only when each acceptance check is a command or an observable result that someone who did not write the code can verify, and the work fits one pull request. Split a bigger issue into several and triage each.

A ticket is a lead: check its claims against the code before you believe them, and correct the issue where it is wrong.
