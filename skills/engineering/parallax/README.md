<p align="center"><img src="assets/logo.svg" alt="Parallax logo" width="110"></p>

<h1 align="center">Parallax</h1>

<p align="center">
<i><b>parallax</b>, noun: the effect by which the position of an object seems to change<br>
when it is looked at from different positions.</i>
</p>

Parallax is a Claude Code plugin. It gives a repo docs for people and docs for agents, and moves
them each time the code changes. Everything it builds is a file in `docs/parallax/`.

## Two positions

Your project is seen from two positions. One is your agent's: it works in the code and changes
more of it than you can read. The other is yours: the picture you supervise through. Left alone,
the two drift apart.

The moment you think "that's not how I imagined it" is worth a look. It can be a stale page, a
real bug, a design flaw or a misunderstanding. Parallax makes those moments visible and gives
each one somewhere to go.

## The one hard rule

**The code is the oracle. Docs follow. Neither implies that the code is correct.**

- When docs and code disagree, the page changes. No skill changes code to match a doc.
- If the code has a bug, the docs describe the behaviour with the bug. A strange behaviour in
  plain words is easier to question.
- Docs are leads. An agent checks a claim in the code before it relies on it.

## Install

```text
/plugin marketplace add LuCazzola/skills
/plugin install parallax@lucazzola
```

Then, in the repo you want to document:

```text
/parallax:init
```

It builds the docs, or ports yours after it shows you the mapping, and asks where to host them.
Run it again after a plugin update: it shows what changed in the templates and replaces only what
you accept. A file you changed is shown as a diff first, and no page is rewritten before you
decide.

Preview the docs at any time. This needs only Python:

```bash
python3 docs/parallax/tools/serve.py
```

## What you get

Docs split by who reads them, as an MkDocs Material site with a dark mode and diagrams you can
zoom:

| Guide | For | Holds |
|---|---|---|
| **User Guide** | People who supervise the system | Design decisions and their consequences, to check against your own picture |
| **Agent Guide** | Agents that do the work | Code map, recipes, testing, glossary |
| **API** | Both | Reference generated from the code |

A page of the User Guide can hold more than text. It declares a block in a few lines of YAML, and
the site draws it with no library:

| Block | Shows |
|---|---|
| `flow`, `states` | Steps or states the reader clicks, with variants to switch between |
| `plot` | A rule of the code as a curve, with one slider |
| `compare`, `tabs` | Before and after under one slider; the same thing in two forms |
| `media` | A clip or picture that a script of your repo makes |

A page about a sequence is told as a story: the figure stays in view while you scroll, and the
step you read lights up. A docs check that needs no AI validates each block and each path a page
cites.

## The skills

| Skill | When | Does |
|---|---|---|
| `parallax:init` | Once, and again after a plugin update | Builds or ports the docs, or updates an installed repo |
| `parallax:sync` | After code changes, by itself | Moves pages to what the code does now, with the smallest edit |
| `parallax:dive` | Sync doubts something, or you ask | A read-only diver asks whether what docs and code agree on looks like a bug. Also the whole-repo health check |
| `parallax:gap` | Your picture differs from the docs | Reads the code and decides: stale doc, real issue, design flaw or misunderstanding |

`sync` starts through a hook. When an agent ends a turn in which code changed, the hook sends it
to sync, once for each change.

- The hook says nothing when the docs changed with the code, in the same turn or in the same
  commit.
- The hook says nothing in a session nobody watches (`claude -p`, a scheduled agent). There the
  agent's own instructions run the sync.
- Code is every tracked file outside `docs/`, plus new files under a source root. The `code` key
  of `parallax.toml` narrows it.
- Every skill except `init` applies only to a repo with `docs/parallax/parallax.toml`.

## What lands in your repo

```text
docs/parallax/      the pages, the site config, the tools and parallax.toml
CLAUDE.md           a short block between parallax markers, for agents without the plugin
.github/workflows/docs.yml    only if you host with GitHub Actions
```

The rest of the repo stays as it was. A reason the agent inferred is marked "Inferred, not
confirmed" until you confirm it.

## Hosting

`init` asks. GitHub Actions is recommended; a local preview and your own host also work. On a
private repo, GitHub Pages needs a paid plan and the site is public unless you are on Enterprise,
so `init` warns you first.

## The set

Parallax is one of three plugins. Each works alone, and they use each other when a repo has them.

- [azimuth](../azimuth/README.md): development rules and tickets. When `gap`
  or `dive` finds something worth keeping, it files it through azimuth; without azimuth it
  reports it to you. Parallax once kept tickets itself: `azimuth:init` moves them.
- [pulsar](https://lucazzola.github.io/skills/pulsar/): agents that work on the repo while you sleep.
  They start from these docs and keep them current.

## Requirements

- Claude Code. The automatic hook was tested on 2.1.319
- Python 3.11+ and `git` (below 3.11 the hook stays silent and the checks don't run)
- `uv` is optional and speeds up the first preview; Docker is never required

API reference generation is Python first; other languages are best effort.

## Development

```bash
python3 -m unittest discover -s test
bash test/test_templates.sh          # needs Docker, for this repo's tests only
```

`test/scenarios/` holds the pressure scenarios used to prove each skill against a baseline.

After a change to a file under `templates/`, run `python3 scripts/compare.py --record`: it stores
the hashes of this version's templates in `templates.lock.json`, which `init` uses to tell a file
nobody changed from one the user changed. A test fails when the lock is behind. `CHANGELOG.md`
has what changed in each release.

## License

MIT
