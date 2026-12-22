<h1 align="center">Parallax · Azimuth · Pulsar</h1>

<p align="center">
<i>Three Claude Code plugins, named after what a navigator reads from the sky:<br>a position, a direction, and the time.</i>
</p>

A repo that agents work on drifts in three ways. Each plugin stops one of them. Each works alone,
and they use each other when a repo has more than one.

<table>
<tr>
<th width="170">Plugin</th>
<th width="530" align="left">What it is and what it does</th>
<th width="160">Links</th>
</tr>
<tr>
<td align="center"><img src="skills/engineering/parallax/assets/logo.svg" width="56" alt=""><br><b>Parallax</b></td>
<td><b>Agent-friendly, human-readable docs that strictly follow the code.</b><br>It sets up the docs of a repo, tells a session when a change left them behind, and checks them against the code from an independent reading.</td>
<td align="center"><a href="skills/engineering/parallax">skill</a></td>
</tr>
<tr>
<td align="center"><img src="skills/engineering/azimuth/assets/logo.svg" width="56" alt=""><br><b>Azimuth</b></td>
<td><b>Your repo's rulebook, enforced by checks instead of memory, plus tickets that say what's next and store your ideas.</b><br>It writes the rules of a repo in one table, each with its lint, test or review question. Every ticket has one priority and one work state, so an agent knows what to pick up.</td>
<td align="center"><a href="skills/engineering/azimuth">skill</a></td>
</tr>
<tr>
<td align="center"><img src="skills/engineering/pulsar/assets/logo.svg" width="56" alt=""><br><b>Pulsar</b></td>
<td><b>Scheduled agents that ship while you sleep, in workflows you design, on your machine.</b><br>You write the milestones. Scheduled Claude Code agents plan, build, review and merge on a branch of their own, and one page tells you in the morning what waits for you. Their work reaches your main branch when you approve it, and your own sessions go on as before.</td>
<td align="center"><a href="skills/engineering/pulsar">skill</a> &middot; <a href="https://lucazzola.github.io/skills/pulsar/">demo</a></td>
</tr>
</table>

## The cornerstones

Each plugin rests on one rule. The rest of it exists to keep that rule true.

### Parallax: the code is the oracle

> **The code is the oracle. Docs follow. Neither implies that the code is correct.**

You and your agent look at the same project from two positions: the agent from the code, you
from your picture of the system. Parallax keeps the two pictures comparable.

- When docs and code disagree, the page changes. No skill changes code to match a doc.
- When the code has a bug, the docs describe the behaviour with the bug. A strange behaviour,
  said in plain words, is easy to question.
- A doc is a lead, never proof. An agent checks a claim in the code before it relies on it.
- The User Guide tells the project with its real values, conditions and limits. A vague page
  hides the place where your picture and the code differ; an exact one shows it.

### Azimuth: rules held by checks, not by memory

> **Every rule names what enforces it.**

A rule lives in one table, with its reason and the lint, test or review question that holds it.
An agent cannot follow a habit nobody wrote down, and a person forgets one under pressure.

### Pulsar: nothing reaches your main branch without you

> **Agents advance the repo on their own branch. You decide what reaches yours.**

The agents plan, build, review and merge into `agents/pulsar/main`. One pull request carries
their work to your default branch, and it waits for your approval. Every rule they follow is
held by a hook, a role or branch protection, never by a request in a prompt.

## Install

Add the marketplace once:

```
/plugin marketplace add LuCazzola/skills
```

Then install the ones you want:

```
/plugin install parallax@lucazzola
/plugin install azimuth@lucazzola
/plugin install pulsar@lucazzola
```

Run `/parallax:init`, `/azimuth:init` or `/pulsar:init` in a repo to set a plugin up there.

## How they meet

No plugin needs another. In a repo they find each other through the files they install:

- `docs/parallax/parallax.toml` tells the others that the docs follow the code.
- `.skills/azimuth/azimuth.toml` tells the others where the rules, the checks and the tickets are.
- `.skills/pulsar/config.toml` tells the others that agents run on a schedule.

## Development

`skills/engineering/` is the first set. Each folder in it is one plugin with its own version, changelog
and tests. `CLAUDE.md` holds the rules for the set. Another set gets its own folder beside it, under `skills/`.

## License

MIT. See [LICENSE](LICENSE).
