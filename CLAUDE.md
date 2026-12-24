# CLAUDE.md

This repository holds two independent Claude Code plugins, each in its own folder under `skills/engineering/`, and the marketplace of three. `.claude-plugin/marketplace.json` lists them, so each installs alone. The third, pulsar, is in `LuCazzola/pulsar`. A later set of plugins gets its own folder beside it, under `skills/`.

| Folder | Plugin | Owns |
|---|---|---|
| `skills/engineering/parallax/` | parallax | Documentation that follows the code |
| `skills/engineering/azimuth/` | azimuth | Development: rules that name what enforces them, tickets, work states |
| `LuCazzola/pulsar` | pulsar | Autonomy: scheduled local agents, roles, sandbox, dashboard |

## Rules across the three

- Each plugin works alone. No `dependencies` in any `plugin.json`, and no plugin calls another's skills.
- A concept has one owner. The ownership table is in `skills/engineering/azimuth/docs/design.md`; check it before adding a concept anywhere.
- They meet in a target repository through marker files (`docs/parallax/parallax.toml`, `.skills/azimuth/azimuth.toml`, `.skills/pulsar/config.toml`) and through scripts committed there.
- Everything written into these repositories is in English.
- Each plugin keeps its own version in its `plugin.json`, its own `CHANGELOG.md` and its own tests. A change that spans parallax and azimuth is one commit.
- `marketplace.json` names a release tag of pulsar and its commit. Change both after a release there. `skills/engineering/pulsar/` keeps only a pointer and the earlier address of the installer.
- A released version of azimuth or parallax keeps the template hashes of its release in `templates.lock.json`. After a release, a template change waits under "Unreleased" in the changelog; raise the version before `compare.py --record`, which refuses to change a version that has a release tag. The tags are made on GitHub: run `git fetch --tags` first.
- The site of pulsar is in `LuCazzola/pulsar`. The branch `gh-pages` here only sends visitors of the old address there.

Each plugin folder has its own `CLAUDE.md` with its commands and architecture; read it before working there.

## Rules for all three

- A skill exists only for something a person invokes when they need it, or something the model invokes to force a behaviour. No skill for what a script or a file already does.
- Each plugin's entry skill is `init`.
- Text a person reads is short and concrete, in the manner of ASD-STE100: the conclusion first, one fact per sentence, lists for parallel items, details kept one level down.
