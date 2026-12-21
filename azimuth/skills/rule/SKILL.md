---
name: rule
description: Add, change, retire or strengthen a development rule in .skills/azimuth/RULES.md.
argument-hint: "<what the rule should be>"
disable-model-invocation: true
---

# Rule

Change `.skills/azimuth/RULES.md`. Request: $ARGUMENTS

A rule has an ID, the rule, why it exists, and what enforces it. The enforcement ladder is at the top of `RULES.md`.

1. **State it positively and checkably.** "A commit subject is `type(scope): …`", so that a reader can tell whether a given change follows it. Give the reason in one sentence; a rule with no reason you can state is not ready.
2. **Check it is new.** If an existing rule covers it, change that rule. Rules about docs belong to parallax and rules about what unattended agents may do belong to pulsar; send those there.
3. **Choose the enforcement**, aiming as high on the ladder as is cheap here, and say what you found:
   - **Lint**: name the rule code in the linter this repository uses, and add it with its reason in a comment.
   - **Test**: write the architecture test.
   - **Hook / CI**: add the command to `[checks]` in `azimuth.toml`.
   - **Review question**: add a line to the pull-request template.
   - **Judgement**: accept it only after saying why none of the above fits.
4. **Prove the enforcement bites.** Break the rule on purpose, watch the check fail, undo the break. Report what you saw.
5. **Write the row**, with the next free ID in its section. A row enforced by a test names it in backticks: ``Test: `test_name` ``. Retiring a rule removes the row and its enforcement together. Then run `python3 .skills/azimuth/tools/check_rules.py`: it must pass.

Report the rule, where it now sits on the ladder, and what existing code breaks it today, as a count and a few examples. Fixing those is a separate change; offer it.
