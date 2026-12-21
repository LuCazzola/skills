<p align="center"><img src="assets/logo.svg" alt="Azimuth logo" width="110"></p>

<h1 align="center">Azimuth</h1>

<p align="center">
<i><b>azimuth</b>, noun: the direction of a star, given as an angle along the horizon from north.</i>
</p>

Azimuth is a Claude Code plugin. It writes down how a repo is developed, as rules that each name
what checks them, and it keeps tickets with one priority and one work state. Everything it
installs is a file in your repo.

## The one hard rule

**Every rule names what enforces it.**

Most repos have rules as habits. An agent cannot follow a habit it was never told, and a person
forgets one under pressure. Azimuth writes each rule down in one table, with its reason and its
check:

| ID | Rule | Why | Enforced by |
|---|---|---|---|
| T2 | A test is never edited to make it pass. | An edited test hides the regression it was there to catch. | Review question |
| L4 | An API that was removed is banned by lint, with a message naming what replaced it. | It otherwise returns through old habits and old examples. | Lint |
| L3 | An architecture rule (import layers, file layout, naming) is a test. | Prose about structure drifts; a test does not. | Test |
| T6 | Verify end to end before calling something done. | Compiling is not working. | Judgement |

The last column is a ladder. A rule moves up when something is built to enforce it:

```text
Lint  >  Test  >  Hook / CI  >  Review question  >  Judgement
strongest                                           said openly: nothing checks it
```

A script keeps the table honest. `check_rules.py` fails when a row cites a test that is gone, or
when a rule test has no row.

## Install

```text
/plugin marketplace add LuCazzola/azimuth
/plugin install azimuth@azimuth
```

Then, in your repo:

```text
/azimuth:init
```

It reads how the repo already works, proposes rules, and installs only what you accept. Run it
again after a plugin update: it shows what changed and replaces nothing without a yes.

## Tickets that say where they stand

Work that is left undone becomes a ticket: a GitHub issue, or a row in a table of ideas when
GitHub is not there. Each issue has one priority and one work state, and the scripts keep it so.

```mermaid
flowchart LR
  T[needs-triage] --> A[ready-for-agent]
  T --> H[needs-human]
  T --> I[needs-info]
  A --> P[in-progress] --> R[in-review] --> D([merged])
  R --> C[changes-requested] --> P
  A -.-> B[blocked] -.-> A
```

| Priority | Means |
|---|---|
| `Prio:CRITICAL` | Breaks a run, or may harm people, systems or data |
| `Prio:HIGH` | To be solved first, though it breaks nothing |
| `Prio:WANTED` | Worth doing, not urgent |
| `Prio:MINOR` | Small, cheap fixes |

- An issue never shows two states: `set_state.py` removes the old label when it sets the new one.
- A task that waits for another issue is `blocked`, and is released when that issue closes.
- A ticket is not opened twice: `open_ticket.py` looks for a duplicate first.

## What lands in your repo

```text
.skills/azimuth/
  RULES.md          the rules, each with its reason and what enforces it
  azimuth.toml     the check commands, fast and full, and the label names
  tickets/          how tickets work, and the table of ideas
  tools/            check.py, check_rules.py and the ticket scripts
.githooks/pre-push  runs the fast checks
.github/            a bug template and a pull-request template
```

The tools need only Python and `gh`. Nothing runs on a server.

## The skills

| Skill | When | Does |
|---|---|---|
| `azimuth:init` | Once, and again after a plugin update | Proposes rules from how the repo works, installs what you accept |
| `azimuth:rule` | You want a rule | Adds or strengthens a rule, and proves that its check bites |
| `azimuth:ticket` | Something is left undone | Files it: an issue, or a row in the ideas table |
| `azimuth:triage` | Issues pile up | Moves an issue between work states, up to "ready for an agent" |

Claude starts `ticket` and `triage` by itself when the moment fits.

## The set

Azimuth is one of three plugins. Each works alone, and they use each other when a repo has them.

- [parallax](https://github.com/LuCazzola/parallax): docs that follow the code.
- [pulsar](https://lucazzola.github.io/pulsar/): agents that work on the repo while you sleep.
  They obey Azimuth's rules and move issues through its work states.

## Status

Unit-tested, and in use on one real repo with scheduled agents. [CHANGELOG.md](CHANGELOG.md) lists
what that first run changed. Expect faults.

## Requirements

- Claude Code
- Python 3.11+ and `git`
- `gh` for GitHub issues. Without it you get the ideas table only

## Development

```bash
python3 -m unittest discover -s test
claude plugin validate .
```

## License

MIT
