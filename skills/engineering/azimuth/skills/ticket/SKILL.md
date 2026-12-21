---
name: ticket
description: Use in a repo with .skills/azimuth/azimuth.toml when something should be kept for later, such as "we should someday", "note that" or "park this", or when a bug is noticed and left unfixed.
---

# Ticket

Only for a repo with `.skills/azimuth/azimuth.toml`; elsewhere this skill does not apply, so carry on normally.

Keep the thought and carry on with the task at hand. Capture here; designing the idea is a separate job. The rules are in `.skills/azimuth/tickets/README.md`, the scripts in `.skills/azimuth/tools/`.

## Steps

1. **Pick the kind.** Nothing is broken yet: `idea`. Something is broken or loose: an issue, tiered `critical` (breaks a run, or may harm people, systems or data), `high` (to be solved first, though it breaks nothing), `wanted`, or `minor`.
2. **Separate what you know.** The issue text holds only what was observed. How to see it again goes in `--repro`; your guess at the reason goes in `--cause`.
3. **Check the gate.** Ideas stay in the repo, so file them straight away. For an issue, read `[tickets] auto_file_issues` in `.skills/azimuth/azimuth.toml` and run `gh repo view --json visibility`:

| `auto_file_issues` | Repo | Action |
|---|---|---|
| `always` | any | File |
| `private` (default) | private | File |
| `private` (default) | public | Show the draft and ask first |
| `never` | any | Show the draft and ask first |
| any | not on GitHub | Offer an idea instead |

   An issue on a public repo publishes paths and behaviour under the user's name, and that is hard to undo. The gate holds under time pressure, and `open_ticket.py` holds it too: on a row that says "ask first" it opens the issue only with `--approved`, which you pass after the user's yes and never before. In a session where nobody can answer, a row that says "ask first" means: file an `idea` instead and name the tier you would have chosen.

4. **File it** with `python3 .skills/azimuth/tools/open_ticket.py`, and report the ID. When the script stops because an open issue looks the same, read that issue: comment there with what is new (`gh issue comment <n>`), or run the command again with `--new` if yours is a different issue.
