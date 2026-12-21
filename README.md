<h1 align="center">Parallax · Azimuth · Pulsar</h1>

<p align="center">
<i>Three Claude Code plugins, named after what a navigator reads from the sky:<br>a position, a direction, and the time.</i>
</p>

A repo that agents work on drifts in three ways. Each plugin stops one of them. Each works alone,
and they use each other when a repo has more than one.

| | Plugin | It answers | Without it |
|---|---|---|---|
| <img src="engineering/parallax/assets/logo.svg" width="44" alt=""> | [**Parallax**](engineering/parallax/README.md) | Where are things really? | The docs drift from the code |
| <img src="engineering/azimuth/assets/logo.svg" width="44" alt=""> | [**Azimuth**](engineering/azimuth/README.md) | Which way do we go? | The work drifts from the rules |
| <img src="engineering/pulsar/assets/logo.svg" width="44" alt=""> | [**Pulsar**](engineering/pulsar/README.md) | When does it happen? | Nothing moves unless you push |

[The site](https://lucazzola.github.io/skills/pulsar/) shows Pulsar at work.

## Install

Add the marketplace once:

```
/plugin marketplace add LuCazzola/skills
```

Then install one plugin, or the set:

```
/plugin install parallax@lucazzola
/plugin install azimuth@lucazzola
/plugin install pulsar@lucazzola

/plugin install engineering@lucazzola
```

`engineering` holds nothing of its own. It installs the three.

Run `/parallax:init`, `/azimuth:init` or `/pulsar:init` in a repo to set a plugin up there.

## How they meet

No plugin needs another. In a repo they find each other through the files they install:

- `docs/parallax/parallax.toml` tells the others that the docs follow the code.
- `.skills/azimuth/azimuth.toml` tells the others where the rules, the checks and the tickets are.
- `.skills/pulsar/config.toml` tells the others that agents run on a schedule.

## Development

`engineering/` is the first set. Each folder in it is one plugin with its own version, changelog
and tests. `CLAUDE.md` holds the rules for the set. Another set gets its own folder beside it.

## License

MIT. See [LICENSE](LICENSE).
