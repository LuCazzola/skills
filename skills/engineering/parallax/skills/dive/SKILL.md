---
name: dive
description: Use in a repo with docs/parallax/parallax.toml when docs and code may agree on something wrong, when a docs sync wrote something that looks off or touched a design decision or new subsystem, or when asked whether the docs are healthy, in place, or need a whole-repo check.
---

# Dive

Only for a repo with `docs/parallax/parallax.toml`; elsewhere this skill does not apply, so carry
on normally.

**The code is the oracle, docs follow, and neither implies correctness.** A dive asks two
questions: do docs and code agree, and even if they do, does what they agree on look like
a bug? Dive changes nothing itself and never changes code.

## Steps

1. Pick the mode: **targeted** when a sync sent you here, **whole-repo** when asked about
   the docs overall or when `parallax:init` is porting.
2. Run `python3 docs/parallax/tools/check_docs.py` and keep its output. When `parallax.toml` says
   `user_guide_style = "ste100"`, also run it with `--style`: each line it prints is a sentence
   over 20 words on a page that claims the style.
3. Dispatch the `parallax:diver` subagent with the brief below. Done when it returns a verdict
   block for every claim.
4. Act on the verdicts:

| Verdict | Targeted | Whole-repo |
|---|---|---|
| `mismatch` | Return it to sync, which fixes the page toward the code | Goes in the drift report |
| `agrees-suspect` | Record it with the `Bug if` and `Confirm` lines; the page stays as it is | Same, after the user's decision on its group |
| `agrees-nothing-suspicious` | Report it as "nothing found" | Count only |
| `cant-tell` | Report what is missing | Goes in the drift report |

A suspicion is a lead until there is evidence. A page that
accurately describes a suspected bug is correct and stays as it is, because it describes what
the code does; it changes when the code does.

## Briefs

**Targeted:** the changed paths, the pages touched, and what sync thought, labelled as
claims to test. List each statement from those pages as a claim; a label or arrow in a
picture is a statement too.

**Whole-repo:** every page in `docs/parallax/pages/`, split into one
diver per section of the docs so each stays focused. Also ask it to check the structure:
sections grouped by meaning, each index saying why the section exists, the map covering the
top-level code (not with an `[explorer]` table in `parallax.toml`: then a missing map is right), API stubs, `parallax.toml`, and the stub in `CLAUDE.md`.

**Style findings** are not verdicts on a claim: the sentence may be true. Targeted: return those
on the touched pages to sync, which splits each sentence and keeps every fact. Whole-repo: they
go in the drift report as one group, "sentences over 20 words", with the pages and the count.

## Drift report (whole-repo)

Nobody may remember why old code is the way it is, so ask once per group, not per mismatch.
Group mismatches by likely cause, and for each group give: the cause, the pages, one example,
and the two decisions to take: update these pages now, and is this worth recording. The
outcome of a decision is a docs edit or a recorded suspicion. Edit pages only after the decision.

## Recording a suspicion

Parallax keeps docs; it does not keep tickets. When a step says to record something:

- If `.skills/azimuth/azimuth.toml` exists, file it with `python3 .skills/azimuth/tools/open_ticket.py`, following `.skills/azimuth/tickets/README.md`: an issue when something is broken, an idea when nothing is broken yet.
- Otherwise put it in your reply: where it is, what was observed, and what would confirm it. Say that it is stored nowhere, so the person can keep it their own way.
