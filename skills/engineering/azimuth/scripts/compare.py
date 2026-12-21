#!/usr/bin/env python3
"""Compare the plugin's templates with what a repository has installed, for `init` run on a
repository that is already set up. Prints one line per file with its state, and changes
nothing unless asked.

  compare.py [repo]                  the report
  compare.py [repo] --json           the same, for a program
  compare.py [repo] --diff <path>    the installed file against its template
  compare.py [repo] --apply <path>…  replace installed files with their templates
  compare.py [repo] --rename         move a repository set up under the plugin's earlier name, meridian
  compare.py [repo] --stamp          record the plugin version in the repository's marker file
  compare.py --record                (plugin maintenance) store this version's template hashes

States:
  same     the installed file is the template
  new      the template has it, the repository does not
  update   the installed file is the template of an earlier release: nobody changed it, replace it
  behind   the same, but it was left old at the last update and the template did not change since
  yours    you changed it, and the template did not change since: leave it
  changed  you changed it and the template changed too: read the diff, then decide
  taken    (a row) the template's new row has an ID the repository gave to a rule of its own
  declined the repository left it out on purpose: `[update] declined` in the marker file names it
           (a path, a rule ID, or a key such as `rules.tests`, which is then not listed as missing)
  data     filled by the repository (a table of ideas, a list): never replaced
A file made of keyed rows or keys (a rule table, a TOML file) is yours as a whole; its rows
and keys are compared one by one instead.
"""
import argparse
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
MARKER = ".skills/azimuth/azimuth.toml"       # holds `version = "<plugin version>"`
TREES = {"azimuth": ".skills/azimuth"}        # template folder -> installed folder
SINGLE = {                                      # template file -> installed file
    "githooks/pre-push": ".githooks/pre-push",
    "github/ISSUE_TEMPLATE/bug.md": ".github/ISSUE_TEMPLATE/bug.md",
    "github/pull_request_template.md": ".github/pull_request_template.md",
}
BLOCKS = {"CLAUDE-stub.md": ("CLAUDE.md", "<!-- azimuth:start -->", "<!-- azimuth:end -->")}
ROWS = {"azimuth/RULES.md"}                    # tables compared row by row, by the ID in the first cell
KEYS = {"azimuth/azimuth.toml"}               # TOML compared key by key
DATA = {"azimuth/tickets/ideas.md"}            # the repository's own content
# The plugin was first named meridian. `--rename` moves such a repository to this name.
OLD_TREE, OLD_MARKER = ".skills/meridian", "meridian.toml"
RENAMES = [(re.compile(r"\.skills/meridian\b"), ".skills/azimuth"),
           (re.compile(r"\bmeridian\.toml\b"), "azimuth.toml"),
           (re.compile(r"\bmeridian:(?=start\b|end\b|init\b|rule\b|ticket\b|triage\b)"), "azimuth:")]
# ---------------------------------------------------------------------------------------

ROW_ID = re.compile(r"^\|\s*`?([A-Za-z]+\d+|\d+)`?\s*\|")


def digest(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()[:16]


def plugin_version():
    return json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())["version"]


def template_files():
    """Template path (from templates/) -> installed path (from the repository root)."""
    files = dict(SINGLE)
    for tree, target in TREES.items():
        for path in sorted((TEMPLATES / tree).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                rel = path.relative_to(TEMPLATES).as_posix()
                files[rel] = f"{target}/{path.relative_to(TEMPLATES / tree).as_posix()}"
    return files


def rows_of(text):
    """ID -> row, for a Markdown table whose first cell is an ID."""
    return {m.group(1): line.strip() for line in text.splitlines() if (m := ROW_ID.match(line))}


def flat(table, prefix=""):
    out = {}
    for key, value in table.items():
        if isinstance(value, dict):
            out.update(flat(value, f"{prefix}{key}."))
        else:
            out[f"{prefix}{key}"] = value
    return out


def snapshot():
    """The hashes of this version's templates: whole files, and each row of the row files."""
    files = {t: digest((TEMPLATES / t).read_bytes()) for t in list(template_files()) + list(BLOCKS)}
    rows = {t: {i: digest(r) for i, r in rows_of((TEMPLATES / t).read_text()).items()} for t in sorted(ROWS)}
    return {"files": files, "rows": rows}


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


def block_of(text, start, end):
    if start not in text or end not in text:
        return None
    return text[text.index(start):text.index(end) + len(end)].strip() + "\n"


def declined(repo):
    """The installed paths, rule IDs and configuration keys the repository left out on purpose."""
    try:
        return set(tomllib.loads((repo / MARKER).read_text()).get("update", {}).get("declined", []))
    except (OSError, tomllib.TOMLDecodeError):
        return set()


def report(repo):
    lock = load_lock()
    installed = installed_version(repo)
    refused = declined(repo)
    older, releases = since(lock, installed)
    now = snapshot()
    out = {"installed": installed, "plugin": plugin_version(), "files": [], "rows": {}, "keys": {}}
    for template, target in template_files().items():
        path = repo / target
        earlier, before = (past(rs, template) for rs in (releases, older))
        if template in DATA:
            state = "data" if path.exists() else "new"
        elif template in ROWS | KEYS:
            state = "yours" if path.exists() else "new"
        else:
            state = state_of(digest(path.read_bytes()) if path.is_file() else None, now["files"][template], earlier, before)
        if state == "new" and refused & {target, template}:
            state = "declined"
        out["files"].append({"state": state, "path": target, "template": template})
        if template in ROWS and path.exists():
            mine, theirs = rows_of(path.read_text()), rows_of((TEMPLATES / template).read_text())
            rows = []
            for rid, row in theirs.items():
                earlier_rows, before_rows = ([r["rows"][template][rid] for r in rs if rid in r["rows"].get(template, {})]
                                             for rs in (releases, older))
                state = state_of(digest(mine[rid]) if rid in mine else None, digest(row), earlier_rows, before_rows)
                if state in ("yours", "changed") and releases and rid not in releases[0]["rows"].get(template, {}):
                    # The ID was free when the repository was set up, and its row was never the
                    # template's: the repository gave the ID to a rule of its own. Tested before
                    # `changed`, or two unrelated rules would be shown as versions of one.
                    state = "taken"
                if state == "new" and rid in refused:
                    state = "declined"
                rows.append({"id": rid, "state": state})
            rows += [{"id": rid, "state": "yours"} for rid in mine if rid not in theirs]
            out["rows"][target] = rows
        if template in KEYS and path.exists():
            mine = flat(tomllib.loads(path.read_text()))
            theirs = flat(tomllib.loads((TEMPLATES / template).read_text()))
            out["keys"][target] = [key for key in theirs if key not in mine and key != "version" and key not in refused]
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
    for entry in sorted(result["files"], key=lambda e: (e["state"] == "same", e["state"], e["path"])):
        print(f"{entry['state']:8} {entry['path']}")
    for target, rows in result["rows"].items():
        moved = [r for r in rows if r["state"] not in ("same", "yours", "declined")]
        if moved:
            print(f"\nrows of {target} (compare each with the template before you replace it):")
            for row in moved:
                print(f"  {row['state']:8} {row['id']}")
    for target, keys in result["keys"].items():
        if keys:
            print(f"\nkeys the template has and {target} lacks:")
            for key in keys:
                print(f"  {key}")


def resolve(repo, name):
    """A template path for an installed path (or a template path) the user named."""
    files = template_files()
    for template, target in files.items():
        if name in (template, target) or (repo / target).resolve() == (repo / name).resolve():
            return template, repo / target
    sys.exit(f"compare: no template installs {name}")


def stamp(repo):
    marker = repo / MARKER
    line = f'version = "{plugin_version()}"'
    lines = marker.read_text().splitlines()
    for i, existing in enumerate(lines):
        if re.match(r"version\s*=", existing):
            lines[i] = line + existing[existing.index("#") - 2:] if "#" in existing else line
            break
        if existing.strip() and not existing.lstrip().startswith("#"):
            lines[i:i] = [line + "   # the plugin version that set up or last updated this repository", ""]
            break
    else:
        lines.append(line)
    marker.write_text("\n".join(lines) + "\n")


def move(repo, source, target):
    """With git when the file is tracked, so the history follows; plainly otherwise."""
    moved = subprocess.run(["git", "mv", str(source), str(target)], cwd=repo, capture_output=True)
    if moved.returncode:
        shutil.move(source, target)


def tracked(repo):
    """The files git tracks; every file when this is not a git repository."""
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=repo, capture_output=True, text=True)
    names = [n for n in listed.stdout.split("\0") if n] if listed.returncode == 0 else []
    return names or [p.relative_to(repo).as_posix() for p in repo.rglob("*") if p.is_file() and ".git" not in p.parts]


def text_of(path):
    try:
        return None if path.is_symlink() or not path.is_file() else path.read_text()
    except (OSError, UnicodeDecodeError):
        return None


def rename(repo):
    """Move the folder and leave the tools working, in one step.
    1. Correct the old name where the repository's own files point at it.
    2. Move the folder and the marker file.
    3. Replace each template nobody touched with this version's, so no tool reads an old path.
    4. Print each mention of the old name that is left, for a person to judge.
    The files of another plugin in `.skills/` are not edited: that plugin's update replaces the
    ones nobody touched, and an edit here would make them look changed by the user."""
    old, new = repo / OLD_TREE, repo / TREES["azimuth"]
    if not (old / OLD_MARKER).exists():
        sys.exit(f"compare: {OLD_TREE}/{OLD_MARKER} not found in {repo}: nothing to rename")
    if new.exists():
        sys.exit(f"compare: {TREES['azimuth']} is already there; remove one of the two folders by hand")
    untouched = {h for release in load_lock().values() for h in release["files"].values()}
    for name in tracked(repo):
        path = repo / name
        if name.startswith(".skills/") and not name.startswith(OLD_TREE + "/"):
            continue
        text = text_of(path)
        if text is None or digest(path.read_bytes()) in untouched:
            continue
        fixed = text
        for pattern, replacement in RENAMES:
            fixed = pattern.sub(replacement, fixed)
        if fixed != text:
            path.write_text(fixed)
            print(f"corrected {name}")
    move(repo, old, new)
    move(repo, new / OLD_MARKER, repo / MARKER)
    print(f"moved {OLD_TREE} to {TREES['azimuth']}, and {OLD_MARKER} to azimuth.toml")
    for entry in report(repo)["files"]:
        if entry["state"] == "update" and entry["template"] in template_files():
            shutil.copy2(TEMPLATES / entry["template"], repo / entry["path"])
            print(f"replaced {entry['path']} (nobody changed it)")
    left = [f"  {name}:{number}: {line.strip()[:120]}" for name in tracked(repo)
            for number, line in enumerate((text_of(repo / name) or "").splitlines(), 1) if "meridian" in line.lower()]
    if left:
        print("\nthe old name is still in these lines; correct each one, or leave it where it is history:")
        print("\n".join(left))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--diff", metavar="PATH")
    parser.add_argument("--apply", nargs="+", metavar="PATH")
    parser.add_argument("--rename", action="store_true")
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
    if args.rename:
        return rename(repo)
    if not (repo / MARKER).exists():
        if (repo / OLD_TREE / OLD_MARKER).exists():
            sys.exit(f"compare: this repository was set up as meridian, the plugin's earlier name: run compare.py --rename first")
        sys.exit(f"compare: {MARKER} not found in {repo}: nothing is installed here")
    if args.diff:
        template, path = resolve(repo, args.diff)
        mine = path.read_text().splitlines(keepends=True) if path.is_file() else []
        theirs = (TEMPLATES / template).read_text().splitlines(keepends=True)
        sys.stdout.writelines(difflib.unified_diff(mine, theirs, f"installed/{path.relative_to(repo)}", f"template/{template}"))
    elif args.apply:
        for name in args.apply:
            template, path = resolve(repo, name)
            if template in ROWS | KEYS | DATA:
                sys.exit(f"compare: {path.relative_to(repo)} holds this repository's own content; edit it, do not replace it")
            path.parent.mkdir(parents=True, exist_ok=True)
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
