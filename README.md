<h1 align="center">Parallax · Azimuth · Pulsar</h1>

<p align="center">
<i>Three Claude Code plugins, named after what a navigator reads from the sky:<br>a position, a direction, and the time.</i>
</p>

A repo that agents work on drifts in three ways. Each plugin stops one of them. Each works alone,
and they use each other when a repo has more than one.

<table>
<tr>
<th width="70"></th>
<th width="130" align="left">Plugin</th>
<th width="220" align="left">It answers</th>
<th width="260" align="left">Without it</th>
<th width="90">Skill</th>
<th width="90">Site</th>
</tr>
<tr>
<td align="center"><img src="skills/engineering/parallax/assets/logo.svg" width="44" alt=""></td>
<td><b>Parallax</b></td>
<td>Where are things really?</td>
<td>The docs drift from the code</td>
<td align="center"><a href="skills/engineering/parallax/README.md">Open</a></td>
<td align="center">&mdash;</td>
</tr>
<tr>
<td align="center"><img src="skills/engineering/azimuth/assets/logo.svg" width="44" alt=""></td>
<td><b>Azimuth</b></td>
<td>Which way do we go?</td>
<td>The work drifts from the rules</td>
<td align="center"><a href="skills/engineering/azimuth/README.md">Open</a></td>
<td align="center">&mdash;</td>
</tr>
<tr>
<td align="center"><img src="skills/engineering/pulsar/assets/logo.svg" width="44" alt=""></td>
<td><b>Pulsar</b></td>
<td>When does it happen?</td>
<td>Nothing moves unless you push</td>
<td align="center"><a href="skills/engineering/pulsar/README.md">Open</a></td>
<td align="center"><a href="https://lucazzola.github.io/skills/pulsar/">Visit</a></td>
</tr>
</table>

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

`skills/engineering/` is the first set. Each folder in it is one plugin with its own version, changelog
and tests. `CLAUDE.md` holds the rules for the set. Another set gets its own folder beside it, under `skills/`.

## License

MIT. See [LICENSE](LICENSE).
