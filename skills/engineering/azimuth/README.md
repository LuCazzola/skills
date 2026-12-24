<p align="center"><img src="assets/logo.svg" alt="Azimuth logo" width="110"></p>

<h1 align="center">Azimuth</h1>

<p align="center">
<i><b>azimuth</b>, noun: the direction of a star, given as an angle along the horizon from north.</i>
</p>

Azimuth is a Claude Code plugin. It does two things in a repo:

- It writes down how the repo is developed, as rules. Each rule names what checks it.
- It keeps tickets. Each issue has one priority and one work state.

Everything it installs is a file in your repo.

## The one hard rule

**Every rule names what enforces it.**

Most repos keep their rules as habits. An agent cannot follow a habit that nobody told it. A
person forgets a habit under pressure. Azimuth writes each rule in one table, with its reason and
its check. Four rows of the default set:

<table>
<tr>
<th width="60" align="left">ID</th>
<th width="380" align="left">Rule</th>
<th width="290" align="left">Why</th>
<th width="130" align="left">Enforced by</th>
</tr>
<tr>
<td>T2</td>
<td>A test is never edited to make it pass.</td>
<td>An edited test hides the regression it was there to catch.</td>
<td>Review question</td>
</tr>
<tr>
<td>L4</td>
<td>An API that was removed is banned by lint, with a message naming what replaced it.</td>
<td>It otherwise returns through old habits and old examples.</td>
<td>Lint</td>
</tr>
<tr>
<td>L3</td>
<td>An architecture rule (import layers, file layout, naming) is a test.</td>
<td>Prose about structure drifts; a test does not.</td>
<td>Test</td>
</tr>
<tr>
<td>T6</td>
<td>Verify end to end before calling something done.</td>
<td>Compiling is not working.</td>
<td>Judgement</td>
</tr>
</table>

The last column is a ladder, from strongest to weakest. A rule moves up when something is built
to enforce it. "Judgement" says openly that nothing checks the rule:

```text
Lint  >  Test  >  Hook or CI  >  Review question  >  Judgement
```

A script keeps the table honest. `check_rules.py` fails in two cases:

- a row names a test that does not exist;
- a rule test has no row.

## A warning when the tests grow too large

Agents write many tests, and some test the same thing twice. So `check.py` compares the lines of
the tests with the lines of the code. Above the limit it prints a warning after the checks:

```text
azimuth: warning: the tests have 0.80 times as many lines as the code (4000 against 5000); the limit is 0.5. No check fails for this.
  Largest: tests/test_api.py (900), tests/test_store.py (700), tests/test_cli.py (400)
  Join or remove a test that catches no mistake that another test does not catch. Never delete a good test to reach the number.
```

- The warning never fails a check. The number is a signal, not a target.
- `max_test_ratio` in `azimuth.toml` is the limit. The default is 0.5, and 0 switches it off.
- It finds tests by the usual folder and file names, such as `tests/`, `foo_test.go` and
  `foo.spec.ts`.
- It counts source files that git tracks. It leaves out blank lines, data, markup, the `docs/`
  folder, and vendored or generated files. Mark any other such file as `linguist-generated` or
  `linguist-vendored` in `.gitattributes`.

## Install

```text
/plugin marketplace add LuCazzola/skills
/plugin install azimuth@lucazzola
```

Then, in your repo:

```text
/azimuth:init
```

`init` reads how the repo already works and proposes rules. It installs only what you accept.
Run it again after a plugin update: it shows what changed, and it replaces nothing without your
yes.

## Tickets that say where they stand

Work that is left undone becomes a ticket. The ticket is a GitHub issue, or a row in a table of
ideas when the repo has no GitHub. Each issue has one priority and one work state. The scripts
make sure that it never has two.

<p align="center"><img src="assets/work-states.svg" alt="The work states of an issue. needs-triage goes to ready-for-agent, needs-human, needs-info or wontfix. ready-for-agent goes to in-progress, in-review and merged. Review can send the work to changes-requested, and from there back to in-progress. A ready issue that waits for another issue goes to blocked, and comes back when that issue closes." width="860"></p>

Each work state is a label. The picture shows the default label names. `[labels]` in
`.skills/azimuth/azimuth.toml` can give a state another name.

<table>
<tr>
<th width="170" align="left">Priority</th>
<th width="690" align="left">Means</th>
</tr>
<tr>
<td><code>Prio:CRITICAL</code></td>
<td>Breaks a run, or may harm people, systems or data</td>
</tr>
<tr>
<td><code>Prio:HIGH</code></td>
<td>To be solved first, though it breaks nothing</td>
</tr>
<tr>
<td><code>Prio:WANTED</code></td>
<td>Worth doing, not urgent</td>
</tr>
<tr>
<td><code>Prio:MINOR</code></td>
<td>Small, cheap fixes</td>
</tr>
</table>

- Every new issue starts in `needs-triage`. It leaves that state only with evidence: a failing
  test, or a command and its output.
- An issue never shows two states. `set_state.py` removes the old label when it sets the new one.
- An issue that waits for another issue is `blocked`. When every issue that blocks it closes,
  `set_state.py --unblock` moves it back: to `ready-for-agent` if it was ready, else to
  `needs-triage`.
- A ticket is not opened twice. `open_ticket.py` looks for a duplicate first.

## What lands in your repo

```text
.skills/azimuth/
  RULES.md          the rules, each with its reason and what enforces it
  azimuth.toml     the check commands, fast and full, the limit for the tests, and the label names
  tickets/          how tickets work, and the table of ideas
  tools/            check.py, check_rules.py, count_tests.py and the ticket scripts
.githooks/pre-push  runs the fast checks before each push
.github/            an issue template for bugs and a pull-request template
CLAUDE.md           a short block that tells agents where the rules and the checks are
```

The tools need only Python and `gh`. Nothing runs on a server. `init` asks before it turns the
git hook on (`git config core.hooksPath .githooks`).

## The skills

<table>
<tr>
<th width="150" align="left">Skill</th>
<th width="230" align="left">When</th>
<th width="480" align="left">Does</th>
</tr>
<tr>
<td><code>azimuth:init</code></td>
<td>Once, and again after a plugin update</td>
<td>Proposes rules from how the repo works, installs what you accept</td>
</tr>
<tr>
<td><code>azimuth:rule</code></td>
<td>You want a rule</td>
<td>Adds or strengthens a rule, and proves that its check bites</td>
</tr>
<tr>
<td><code>azimuth:ticket</code></td>
<td>Something is left undone</td>
<td>Files it: an issue, or a row in the ideas table</td>
</tr>
<tr>
<td><code>azimuth:triage</code></td>
<td>Issues pile up</td>
<td>Moves an issue between work states, up to "ready for an agent"</td>
</tr>
</table>

Claude also starts `ticket` and `triage` by itself: `ticket` when work is left undone, `triage`
when an issue must change state.

## The set

Azimuth is one of three plugins. Each works alone, and they use each other when a repo has them.

- [parallax](../parallax/README.md): docs that follow the code.
- [pulsar](https://lucazzola.github.io/skills/pulsar/): agents that work on the repo while you sleep.
  They obey Azimuth's rules and move issues through its work states.

## Status

Version 0.1.4. Unit-tested, and in use on one real repo with scheduled agents.
[CHANGELOG.md](CHANGELOG.md) lists what each release changed. [docs/design.md](docs/design.md)
holds the design. Expect faults.

## Requirements

- Claude Code
- Python 3.11+ and `git`
- `gh`, for GitHub issues. Without it, azimuth keeps the table of ideas only

## Development

```bash
python3 -m unittest discover -s test
claude plugin validate .
```

After a change to a file under `templates/`, run `python3 scripts/compare.py --record`. It stores
the hashes of this version's templates in `templates.lock.json`. `init` uses them to tell a file
that nobody changed from a file that the user changed. A test fails when the lock is behind.

## License

MIT
