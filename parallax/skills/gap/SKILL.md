---
name: gap
description: Use in a repo with docs/parallax/parallax.toml when someone's picture of the system differs from the docs or code, such as "that's not how I thought this worked", "I imagined X", "why does it do Y", or a surprising result or doubtful design.
---

# Gap

Only for a repo with `docs/parallax/parallax.toml`; elsewhere this skill does not apply, so carry
on normally.

The person's picture differs from the docs or code. **The code is the oracle for what happens,
and neither implies correctness.** The picture is evidence, so find out what the gap means.

A gap ends in a verdict and a docs edit or a recorded suspicion. Code stays exactly as it is, even when the
fix is one line and obviously right. Fixing code is a separate request: offer it, and wait for
the person to ask.

## Steps

1. Read the code the remark touches, then the pages about it. Done when you can quote what
   the code does.
2. Give one verdict per remark:

| Verdict | Means | Action |
|---|---|---|
| **Stale doc** | Code is as intended, the page is out of date | Fix the page toward the code |
| **Real issue** | Code does not do what it is meant to | Record it as an issue; the page states the actual behaviour and links the issue when one was filed |
| **Design flaw** | Code does what was designed, and the design looks wrong | Record it as an idea, or as an issue if it does harm |
| **Misunderstanding** | Code and page agree and are fine | Explain with the reasons, and sharpen the page if it invited the wrong reading |

3. Report each verdict with the code you read, what you did, and any offer to fix.

When the verdict is unclear, ask.

If the person reports a doubt about a design, that is enough for a **design flaw** verdict even
when the page gives a reason for the design: the reason is a trade-off they may no longer want.

| Thought | Reality |
|---|---|
| "The doc states the intent, so I'll fix the code to match" | Docs never drive code. Record the issue. |
| "It's a one-line bug, faster to just fix it" | Record the issue, offer the fix, wait. |
| "The doc explains the design, so there's nothing to record" | Their doubt is worth keeping. Record the idea. |

## Recording a suspicion

Parallax keeps docs; it does not keep tickets. When a step says to record something:

- If `.skills/azimuth/azimuth.toml` exists, file it with `python3 .skills/azimuth/tools/open_ticket.py`, following `.skills/azimuth/tickets/README.md`: an issue when something is broken, an idea when nothing is broken yet.
- Otherwise put it in your reply: where it is, what was observed, and what would confirm it. Say that it is stored nowhere, so the person can keep it their own way.
