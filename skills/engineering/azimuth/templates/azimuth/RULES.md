# Rules

How this repository is developed. Every rule says what enforces it, strongest first:

1. **Lint**: a named rule in the linter's config, with its reason beside it.
2. **Test**: an architecture test.
3. **Hook / CI**: a check that must pass.
4. **Review question**: a line of the pull-request template the author answers.
5. **Judgement**: nothing enforces it. It is still the rule; nobody should take it for a guarantee.

Change this file through `/azimuth:rule`. A rule moves up the list when something is built to enforce it. A row enforced by a test or a lint rule names it in backticks after the ladder word, as in ``Test: `test_layers_stay_apart` ``; `tools/check_rules.py` fails when the name is missing or the test does not exist.

## Testing

| ID | Rule | Why | Enforced by |
|---|---|---|---|
| T1 | Red before green, one slice at a time: write the failing test, then only enough code to pass it. | The test is proven able to fail, and the code stays the size of the requirement. | Judgement |
| T2 | A test is never edited to make it pass. A test changes only when the requirement does, and the pull request says which requirement. | An edited test hides the regression it was there to catch. | Review question |
| T3 | Test behaviour through the public interface: what a caller observes, never private fields, call counts or log lines. | Such a test survives a refactor that leaves behaviour unchanged. | Judgement |
| T4 | Expected values come from an independent source (a known-good literal, a worked example, the spec), never recomputed the way the code does. Break the code and watch the test go red before relying on it. | A test that cannot fail proves nothing. | Judgement |
| T5 | A test file must earn its place: it is one of the kinds listed below. Extend an existing file first. | Every test is run and maintained forever. | Review question |
| T6 | Verify end to end before calling something done, and report what was observed. | Compiling is not working. | Judgement |
| T7 | Each test catches a mistake that no other test catches. The size of the tests is a signal, not a target: never delete a good test to make it smaller. | Two tests of one thing cost twice to run and to change, and find nothing more. | Judgement, with a warning from `.skills/azimuth/tools/check.py` when the tests are large beside the code |

Kinds of test file this repository accepts: <!-- filled in by /azimuth:init -->

## Lint and architecture

| ID | Rule | Why | Enforced by |
|---|---|---|---|
| L1 | Lint is a short, chosen list of rules, each with its reason written beside it, at a pinned linter version. | A rule nobody can explain gets disabled; an unpinned linter fails on a day nothing changed. | Judgement |
| L2 | The pre-push hook and CI run the same commands, through `.skills/azimuth/tools/check.py`. | One definition of "the checks pass". | Hook / CI |
| L3 | An architecture rule (import layers, file layout, naming) is a test. | Prose about structure drifts; a test does not. | Judgement |
| L4 | An API that was removed is banned by lint, with a message naming what replaced it. | It otherwise returns through old habits and old examples. | Judgement |
| L5 | Every row of this file names what enforces it. A test that a row cites exists, and every test in the rule-test files (`[rules] rule_tests`) is cited by a row. | A rule without its check reads as a guarantee it is not, and a test without its rule cannot be judged. | Hook / CI: `.skills/azimuth/tools/check_rules.py` |

## Change flow

| ID | Rule | Why | Enforced by |
|---|---|---|---|
| C1 | Work happens on a `feat/…` or `fix/…` branch and reaches the default branch through a pull request. | The default branch always passed the checks. | Judgement |
| C2 | A commit subject is `type(scope): <the behaviour that is now true>`. | The log reads as a list of what the system does. | Judgement |
| C3 | A fix closes its issue with `Fixes #N: <what fixed it>`. | The issue records the cure, not only the symptom. | Judgement |
| C4 | A pull request merges only with the full checks green. | A red merge becomes everyone's problem. | Judgement |
| C5 | The fast checks run before every push. | A push should not spend a CI run on what a second finds. | Hook / CI |
| C6 | Something noticed and left unfixed becomes a ticket (`.skills/azimuth/tickets/README.md`). | Otherwise it is found again from scratch. | Judgement |

## Design

| ID | Rule | Why | Enforced by |
|---|---|---|---|
| D1 | Question whether new code is needed at all; prefer reuse or the smallest change that solves the actual problem. | Code that is not written has no bugs. | Judgement |
| D2 | Before building anything bigger than a helper, look for an existing tool in the libraries already in use and in well-known open source. Report what was found and why it fits or does not. | The subsystem often exists. | Judgement |
| D3 | A comment states a non-obvious constraint in one to three lines. | A wall of text is skipped as fast as no comment. | Judgement |
| D4 | Ask the human only for what only the human can give: an account, a payment, a licence or licensed files, a new dependency, or a change to a file only the human changes. An unattended session moves such an issue to `ready-for-human` with the question. Any other unclear requirement, scope or design choice is decided by the session: it takes the option easiest to undo, and the pull request states the choice and the reason. What another issue can deliver (a missing tool, missing data, a failing check) is a blocker, not a question: the issue becomes `blocked` on that issue. | The human's time is the scarcest resource; a stated choice that is easy to undo costs less than a question that waits a day. | Judgement |

## Project rules

<!-- Rules specific to this repository, in the same format. IDs start with P. -->
