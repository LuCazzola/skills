<p align="center"><img src="assets/logo.svg" alt="Parallax logo" width="110"></p>

<h1 align="center">Parallax</h1>

<p align="center">
<i><b>parallax</b>, noun: the effect by which the position of an object seems to change<br>
when it is looked at from different positions.</i>
</p>

Parallax is a Claude Code plugin. It gives a repo docs for people and docs for agents. Each time
the code changes, it brings the docs up to date. Everything it builds is a file in
`docs/parallax/`.

## Two positions

Two parties look at your project from two positions:

- **Your agent.** It works in the code, and it changes more of it than you can read.
- **You.** You supervise through your picture of the system.

Left alone, the two drift apart. The moment you think "that's not how I imagined it" is worth a
look. The cause can be a stale page, a real bug, a design flaw or a misunderstanding. Parallax
makes these moments visible, and it gives each one a place to go.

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

`init` builds the docs. When the repo has docs already, it shows you how it maps them, then ports
them. It asks where to host the site.

Run it again after a plugin update. It shows what changed in the templates and replaces only
what you accept. It shows a file that you changed as a diff first. It rewrites no page before
you decide.

Preview the docs at any time. This needs only Python:

```bash
python3 docs/parallax/tools/serve.py
```

## What you get

A Zensical site, with a dark mode and diagrams that you can zoom. The menu stays on the left,
under your logo, and the site's colours come from the logo. Each chapter of the User Guide is laid
out like a designed page: a large title, its opening figure in a dark band, and each section as
text beside a figure you can click, switch or run. A band across the foot of each page names the
next chapter. Its docs are split by who reads them:

<table>
<tr>
<th width="130" align="left">Guide</th>
<th width="250" align="left">For</th>
<th width="480" align="left">Holds</th>
</tr>
<tr>
<td><b>User Guide</b></td>
<td>People who supervise the system</td>
<td>The project told as a walkthrough: what it is, why it exists, its parts in reading order, with exact values and limits, so you can check them against your own picture</td>
</tr>
<tr>
<td><b>Ideas</b></td>
<td>Both, with azimuth</td>
<td>azimuth's ideas table, one card per idea, read from the repo when the site builds</td>
</tr>
<tr>
<td><b>Agent Guide</b></td>
<td>Agents that do the work</td>
<td>Code map, recipes, testing, glossary</td>
</tr>
<tr>
<td><b>API</b></td>
<td>Both</td>
<td>Reference generated from the code</td>
</tr>
</table>

A page of the User Guide can hold more than text. The page declares a block in a few lines of
YAML, and the site draws it with no extra library:

<table>
<tr>
<th width="150" align="left">Block</th>
<th width="710" align="left">Shows</th>
</tr>
<tr>
<td><code>flow</code>, <code>states</code></td>
<td>Steps or states the reader clicks, with variants to switch between</td>
</tr>
<tr>
<td><code>plot</code></td>
<td>A rule of the code as a curve, with one slider</td>
</tr>
<tr>
<td><code>compare</code>, <code>tabs</code></td>
<td>Before and after under one slider; the same thing in two forms</td>
</tr>
<tr>
<td><code>media</code></td>
<td>A clip or picture that a script of your repo makes</td>
</tr>
<tr>
<td><code>cards</code>, <code>cells</code>, <code>status</code>, <code>matrix</code>, <code>choices</code></td>
<td>Parts side by side; rows of cells that form step by step; checks and their state; values between named things; options that rebuild a command or a file</td>
</tr>
</table>

Each kind has a short reference beside the sync skill (`skills/sync/blocks/<kind>.md`).

A page about a sequence is told as a story. The figure stays in view while you scroll, and the
step that you read lights up. A docs check validates each block and each path that a page names.
The check is a script: it needs no AI.

## Let agents explore with a code graph

Parallax is mostly the documentation that people read. To find code, an agent can use an
established tool. This is optional and off by default. Today it can be
[CodeGraph](https://github.com/colbymchenry/codegraph) (MIT, runs on your computer).

```bash
python3 docs/parallax/tools/explorer.py --setup    # turns it on; shows the command to install the tool
python3 docs/parallax/tools/explorer.py --status   # what is there and what is missing
python3 docs/parallax/tools/explorer.py --off
```

- **Parallax never installs the tool.** It shows you the one command. Without the tool, an agent
  searches the code as before.
- **Agents ask through parallax:** `explorer.py "<question>"`. `CLAUDE.md` gets a short pointer that
  says so. Do not run the tool's own installer: it writes to the settings of all your agents.
- **Telemetry is off, by software.** Parallax switches it off for each command, and refuses when the
  tool does not report it as off. When you start the tool yourself, its own setting applies.
- **The version is pinned** in `parallax.toml`. A different version is refused.
- **The index is up to date.** Each question refreshes it first, and the docs hook refreshes it when
  the code changed. Git ignores it.
- **The Agent Guide gets shorter.** It keeps what code does not say: decisions, measured facts,
  recipes, how to test. You need no map of the code. An existing map stays until you delete it.

Another tool is one more file in `docs/parallax/tools/explorers/`.

## The skills

<table>
<tr>
<th width="150" align="left">Skill</th>
<th width="210" align="left">When</th>
<th width="500" align="left">Does</th>
</tr>
<tr>
<td><code>parallax:init</code></td>
<td>Once, and again after a plugin update</td>
<td>Builds or ports the docs, or updates an installed repo</td>
</tr>
<tr>
<td><code>parallax:sync</code></td>
<td>After code changes, by itself</td>
<td>Moves pages to what the code does now, with the smallest edit</td>
</tr>
<tr>
<td><code>parallax:dive</code></td>
<td>Sync doubts something, or you ask</td>
<td>A read-only diver asks whether what docs and code agree on looks like a bug. Also the whole-repo health check</td>
</tr>
<tr>
<td><code>parallax:gap</code></td>
<td>Your picture differs from the docs</td>
<td>Reads the code and decides: stale doc, real issue, design flaw or misunderstanding</td>
</tr>
</table>

`sync` starts through a hook. When an agent ends a turn in which code changed, the hook tells it
to run `sync`. It does this once for each change.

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
CLAUDE.md           a short block between parallax markers, for agents without the plugin;
                    a second one when you turn an explorer on
.github/workflows/docs.yml    only if you host with GitHub Actions
.github/workflows/docs-publish.yml    only if Actions publishes the site to another repository
```

The rest of the repo stays as it was. When the agent infers the reason for a design decision, the
page marks it "Inferred, not confirmed" until you confirm it.

## Hosting

`init` asks where to host the site. GitHub Actions is the recommended choice. A local preview and
your own host also work.

On a private repo, GitHub Pages needs a paid plan, and the site is public unless you are on
GitHub Enterprise. `init` warns you about this first.

### Private code, public site

The site can go to a second repository, one that is public and holds the built site only. The pages
stay beside your code. Name that repository at the end of `docs/parallax/parallax.toml`:

```toml
[publish]
repository = "my-docs/my-project"   # served at https://my-docs.github.io/my-project/
forbidden = ["codename"]            # words that must never be on the site
```

Then:

```bash
python3 docs/parallax/tools/publish.py --setup --local   # once: switches GitHub Pages on
python3 docs/parallax/tools/publish.py --check           # builds and looks for leaks, pushes nothing
python3 docs/parallax/tools/publish.py                   # builds, looks for leaks, pushes
```

- **One command is enough.** It uses your own Git login. A GitHub Actions workflow can do the same,
  but a private repo has a limited number of Actions minutes.
- **Setup asks for one yes**, then does through `gh` what your login may do. It prints what is left.
- **For Actions**, run `--setup` without `--local`. It makes a deploy key for that one repository.
  An organisation can block deploy keys: setup looks first, and names the setting.
  The private key goes straight into your project's Actions secret, and it is kept nowhere else.
- **A leak stops the copy.** The check reads the built site. It looks for keys, passwords in URLs,
  e-mail addresses, home paths, internal hosts, private IP addresses, source maps, files that do not
  belong on a site, and your forbidden words. It names the file and the line, never the whole secret.
- **An exception needs a reason.** Add it under `[[publish.allow]]`, with `match` and `reason`.
- **The public commits say nothing about you:** a fixed author, a fixed message, no hash.

The check cannot tell that a sentence is confidential: read the pages before you publish them. The
`Code:` lines name files of your repo, and an API page shows signatures. What was public once stays
in the history of the public repository.

## The set

Parallax is one of three plugins. Each works alone, and they use each other when a repo has them.

- [azimuth](../azimuth/README.md): development rules and tickets. When `gap` or `dive` finds
  something worth keeping, it files a ticket through azimuth. Without azimuth, it tells you.
  Older versions of parallax kept tickets themselves: `azimuth:init` moves them.
- [pulsar](https://lucazzola.github.io/skills/pulsar/): agents that work on the repo while you sleep.
  They start from these docs and keep them current.

## Status

Version 0.1.11. Unit-tested. [CHANGELOG.md](CHANGELOG.md) lists what each
release changed. Expect faults.

## Requirements

- Claude Code. The automatic hook was tested on version 2.1.319
- Python 3.11+ and `git`. Below 3.11 the hook stays silent and the checks do not run
- `uv` is optional: it makes the first preview faster. Docker is never required

API reference generation is Python first; other languages are best effort.

## Development

```bash
python3 -m unittest discover -s test
bash test/test_templates.sh          # needs Docker, for this repo's tests only
```

`test/scenarios/` holds the pressure scenarios used to prove each skill against a baseline.

After a change to a file under `templates/`, run `python3 scripts/compare.py --record`. It stores
the hashes of this version's templates in `templates.lock.json`. `init` uses them to tell a file
that nobody changed from a file that the user changed. A test fails when the lock is behind.

## License

MIT
