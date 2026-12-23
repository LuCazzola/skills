#!/usr/bin/env python3
"""Compare the plugin's templates with what a repository has installed, for `init` run on a
repository that is already set up. Prints one line per file with its state, and changes
nothing unless asked.

  compare.py [repo]                  the report
  compare.py [repo] --json           the same, for a program
  compare.py [repo] --diff <path>    the installed file against its template
  compare.py [repo] --apply <path>…  replace installed files with their templates
  compare.py [repo] --stamp          record the plugin version in the repository's marker file
  compare.py --record                (plugin maintenance) store this version's template hashes

States:
  same     the installed file is the template
  new      the template has it, the repository does not
  update   the installed file is the template of an earlier release: nobody changed it, replace it
  behind   the same, but it was left old at the last update and the template did not change since
  yours    you changed it, and the template did not change since: leave it
  changed  you changed it and the template changed too: read the diff, then decide
  absent   an optional file this repository does not use (a workflow, a compose file)
A file init fills for the repository (mkdocs.yml, parallax.toml) is yours as a whole: the report
lists the lines or keys the template has and the file lacks. Pages are the repository's own
content and are not compared here.
"""
import argparse
from collections import Counter
import difflib
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
TEMPLATES = PLUGIN / "templates"
LOCK = PLUGIN / "templates.lock.json"

# ---- what this plugin installs, and where ---------------------------------------------
MARKER = "docs/parallax/parallax.toml"          # holds `version = "<plugin version>"`
TREES = {"docs/parallax": "docs/parallax"}      # template folder -> installed folder
SKIP = ("docs/parallax/pages/",)                # under a tree, the repository's own content...
KEEP = ("docs/parallax/pages/javascripts/", "docs/parallax/pages/stylesheets/")  # ...but for these
WORKFLOWS = (".github/workflows/docs.yml", ".github/workflows/docs-publish.yml")  # a repository uses one, or none
SINGLE = {name: name for name in WORKFLOWS}
OPTIONAL = {*WORKFLOWS, "docs/parallax/docker-compose.yml"}
BLOCKS = {"CLAUDE-stub.md": ("CLAUDE.md", "<!-- parallax:start -->", "<!-- parallax:end -->")}
LINES = {"docs/parallax/mkdocs.yml": "nav:"}    # compared line by line, up to the line that starts so
KEYS = {"docs/parallax/parallax.toml"}          # TOML compared key by key
PLACEHOLDER = re.compile(r"\{\{(site_name|repo_url|source_root|default_branch)\}\}")
# ---------------------------------------------------------------------------------------


def digest(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()[:16]


def plugin_version():
    return json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())["version"]


def template_files():
    """Template path (from templates/) -> installed path (from the repository root)."""
    files = {name: target for name, target in SINGLE.items() if (TEMPLATES / name).is_file()}
    for tree, target in TREES.items():
        for path in sorted((TEMPLATES / tree).rglob("*")):
            rel = path.relative_to(TEMPLATES).as_posix()
            if path.is_file() and "__pycache__" not in path.parts and (not rel.startswith(SKIP) or rel.startswith(KEEP)):
                files[rel] = f"{target}/{path.relative_to(TEMPLATES / tree).as_posix()}"
    return files


def filled(template):
    """Whether init fills placeholders in this template, so the installed file never equals it."""
    return bool(PLACEHOLDER.search((TEMPLATES / template).read_text(errors="replace")))


def shape(text):
    """A pattern that matches the template's text with any value in each placeholder."""
    parts = PLACEHOLDER.split(text)[::2]  # the split keeps each group at the odd places
    return "(?s)" + ".+?".join(re.escape(part) for part in parts)


def flat(table, prefix=""):
    out = {}
    for key, value in table.items():
        if isinstance(value, dict):
            out.update(flat(value, f"{prefix}{key}."))
        else:
            out[f"{prefix}{key}"] = value
    return out


def snapshot():
    """This version's templates: the hash of each file, and the text of each file init fills."""
    names = list(template_files()) + list(BLOCKS)
    files = {t: digest((TEMPLATES / t).read_bytes()) for t in names}
    texts = {t: (TEMPLATES / t).read_text() for t in names if t not in LINES and t not in KEYS and filled(t)}
    return {"files": files, "texts": texts}


def load_lock():
    return json.loads(LOCK.read_text()) if LOCK.exists() else {}


def version_key(version):
    return [int(n) for n in re.findall(r"\d+", version)]


def since(lock, installed):
    """The releases before the recorded one, and the recorded one and later. With no version
    recorded, every release is in the second list."""
    versions = sorted(lock, key=version_key)
    # The numbers restarted once. A release from before is under `0.0.0-<its number>`. A number
    # used on both sides counts from the earlier one: more releases compared, none missed.
    start = next((v for v in (f"0.0.0-{installed}", installed) if v in lock), None)
    later = [v for v in versions if not start or version_key(v) >= version_key(start)]
    return [lock[v] for v in versions if v not in later], [lock[v] for v in later]


def past(releases, template, part="files"):
    """What this template was in each of these releases: its hash, or its text for a file init fills."""
    return [r[part][template] for r in releases if template in r.get(part, {})]


def installed_version(repo):
    try:
        return tomllib.loads((repo / MARKER).read_text()).get("version")
    except (OSError, tomllib.TOMLDecodeError):
        return None


def state_of(mine, now, earlier, older=()):
    """`mine` and `now` are hashes; `earlier` the hashes this template had in the recorded release
    and later, `older` the hashes it had before."""
    if mine is None:
        return "new"
    if mine == now:
        return "same"
    if mine in earlier:
        return "update"
    if mine in older:
        # Nobody changed it: it was left old at the last update. Offer it again only when the
        # template changed since then.
        return "update" if any(h != now for h in earlier) else "behind"
    return "changed" if any(h != now for h in earlier) else "yours"


def filled_state(mine, now, earlier, older=()):
    """The same for a file init fills: `now`, `earlier` and `older` are template texts, matched by shape."""
    if mine is None:
        return "new"
    if re.fullmatch(shape(now), mine):
        return "same"
    if any(re.fullmatch(shape(text), mine) for text in earlier):
        return "update"
    if any(re.fullmatch(shape(text), mine) for text in older):
        return "update" if any(text != now for text in earlier) else "behind"
    return "changed" if any(text != now for text in earlier) else "yours"


def block_of(text, start, end):
    if start not in text or end not in text:
        return None
    return text[text.index(start):text.index(end) + len(end)].strip() + "\n"


def missing_lines(mine, template, stop):
    """The template's lines the installed file lacks, up to the line that starts with `stop`;
    a line init fills, and a comment, do not count. A line counts as often as it appears."""
    have = Counter(line.split("  #")[0].strip() for line in mine.splitlines())
    out = []
    for line in template.splitlines():
        if line.startswith(stop):
            break
        bare = line.split("  #")[0].strip()
        if not bare or bare.startswith("#") or PLACEHOLDER.search(line):
            continue
        if have[bare]:
            have[bare] -= 1  # a line the template has twice (`type: module`) is found twice
        else:
            out.append(line.rstrip())
    return out


def report(repo):
    lock = load_lock()
    installed = installed_version(repo)
    older, releases = since(lock, installed)
    now = snapshot()
    out = {"installed": installed, "plugin": plugin_version(), "files": [], "lines": {}, "keys": {}}
    for template, target in template_files().items():
        path = repo / target
        if template in KEYS or template in LINES:
            state = "yours" if path.exists() else "new"
        elif not path.is_file() and template in OPTIONAL:
            state = "absent"
        elif template in now["texts"]:
            earlier, before = (past(rs, template, "texts") for rs in (releases, older))
            state = filled_state(path.read_text() if path.is_file() else None, now["texts"][template], earlier, before)
        else:
            earlier, before = (past(rs, template) for rs in (releases, older))
            state = state_of(digest(path.read_bytes()) if path.is_file() else None, now["files"][template], earlier, before)
        out["files"].append({"state": state, "path": target, "template": template})
        if template in LINES and path.exists():
            out["lines"][target] = missing_lines(path.read_text(), (TEMPLATES / template).read_text(), LINES[template])
        if template in KEYS and path.exists():
            mine = flat(tomllib.loads(path.read_text()))
            theirs = flat(tomllib.loads(PLACEHOLDER.sub("x", (TEMPLATES / template).read_text())))
            out["keys"][target] = [key for key in theirs if key not in mine and key != "version"]
    for template, (target, start, end) in BLOCKS.items():
        path = repo / target
        mine = block_of(path.read_text(), start, end) if path.is_file() else None
        earlier, before = (past(rs, template) for rs in (releases, older))
        state = state_of(digest(mine) if mine else None, digest((TEMPLATES / template).read_text().strip() + "\n"), earlier, before)
        out["files"].append({"state": state, "path": f"{target} (the block between its markers)", "template": template})
    return out


def print_report(result):
    print(f"installed: {result['installed'] or 'no version recorded (set up before versions were recorded)'}"
          f"    plugin: {result['plugin']}")
    for entry in sorted(result["files"], key=lambda e: (e["state"] in ("same", "absent"), e["state"], e["path"])):
        print(f"{entry['state']:8} {entry['path']}")
    for target, lines in result["lines"].items():
        if lines:
            print(f"\nlines the template has and {target} lacks:")
            for line in lines:
                print(f"  {line}")
    for target, keys in result["keys"].items():
        if keys:
            print(f"\nkeys the template has and {target} lacks:")
            for key in keys:
                print(f"  {key}")


def resolve(repo, name):
    """A template path for an installed path (or a template path) the user named."""
    for template, target in template_files().items():
        if name in (template, target) or (repo / target).resolve() == (repo / name).resolve():
            return template, repo / target
    sys.exit(f"compare: no template installs {name}")


def values(template, mine):
    """What the installed file holds where the template has placeholders, by name."""
    text = (TEMPLATES / template).read_text()
    names = PLACEHOLDER.findall(text)
    lines = dict.fromkeys(names)
    for line in text.splitlines():
        found = PLACEHOLDER.findall(line)
        if len(found) != 1 or lines[found[0]] is not None:
            continue
        before, _, after = PLACEHOLDER.split(line)
        for candidate in mine.splitlines():
            if candidate.startswith(before) and candidate.endswith(after) and len(candidate) > len(before) + len(after):
                lines[found[0]] = candidate[len(before):len(candidate) - len(after)]
                break
    return lines


def stamp(repo):
    marker = repo / MARKER
    line = f'version = "{plugin_version()}"'
    lines = marker.read_text().splitlines()
    for i, existing in enumerate(lines):
        if re.match(r"version\s*=", existing):
            lines[i] = line + existing[existing.index("#") - 2:] if "#" in existing else line
            break
        if existing.strip() and not existing.lstrip().startswith("#"):
            lines[i:i] = [line + "   # the plugin version that set up or last updated these docs"]
            break
    else:
        lines.append(line)
    marker.write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--diff", metavar="PATH")
    parser.add_argument("--apply", nargs="+", metavar="PATH")
    parser.add_argument("--stamp", action="store_true")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    if args.record:
        lock = load_lock()
        version, now = plugin_version(), snapshot()
        tag = f"{PLUGIN.name}-v{version}"
        released = subprocess.run(["git", "-C", str(PLUGIN), "tag", "-l", tag], capture_output=True, text=True).stdout.strip()
        if released and lock.get(version) not in (None, now):
            sys.exit(f"compare: {version} is released (tag {tag}), and its hashes must stay those of the release. "
                     "Raise the version in plugin.json first, then record")
        lock[version] = now
        LOCK.write_text(json.dumps(dict(sorted(lock.items(), key=lambda kv: version_key(kv[0]))), indent=1) + "\n")
        return
    if not (repo / MARKER).exists():
        sys.exit(f"compare: {MARKER} not found in {repo}: nothing is installed here")
    if args.diff:
        template, path = resolve(repo, args.diff)
        mine = path.read_text().splitlines(keepends=True) if path.is_file() else []
        theirs = (TEMPLATES / template).read_text().splitlines(keepends=True)
        sys.stdout.writelines(difflib.unified_diff(mine, theirs, f"installed/{path.relative_to(repo)}", f"template/{template}"))
    elif args.apply:
        for name in args.apply:
            template, path = resolve(repo, name)
            if template in KEYS or template in LINES:
                sys.exit(f"compare: {path.relative_to(repo)} holds this repository's own content; edit it, do not replace it")
            path.parent.mkdir(parents=True, exist_ok=True)
            if filled(template):  # keep the values this repository filled in
                text, mine = (TEMPLATES / template).read_text(), path.read_text() if path.is_file() else ""
                kept = values(template, mine)
                if any(value is None for value in kept.values()):
                    sys.exit(f"compare: cannot tell what {path.relative_to(repo)} holds for "
                             f"{', '.join(k for k, v in kept.items() if v is None)}; fill the template by hand")
                path.write_text(PLACEHOLDER.sub(lambda m: kept[m.group(1)], text))
            else:
                shutil.copy2(TEMPLATES / template, path)
            print(f"replaced {path.relative_to(repo)}")
    elif args.stamp:
        stamp(repo)
        print(f"{MARKER}: version = \"{plugin_version()}\"")
    elif args.json:
        print(json.dumps(report(repo), indent=1))
    else:
        print_report(report(repo))


if __name__ == "__main__":
    main()
