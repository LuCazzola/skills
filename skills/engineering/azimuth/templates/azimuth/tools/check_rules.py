"""Check that RULES.md stays true to its checks. It fails when a rule row names nothing that
enforces it (no ladder word, or `Test` or `Lint` with no name in backticks after it), when a
row cites a test that does not exist, when a rule test is cited by no row, or when two rows
share an ID. `[rules]` in azimuth.toml says where the tests are."""

from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from pathlib import Path

AZIMUTH = Path(__file__).resolve().parents[1]
REPO = AZIMUTH.parents[1]  # the folder is <repo>/.skills/azimuth
RULES = AZIMUTH / "RULES.md"
LADDER = ("lint", "test", "hook", "ci", "review question", "judgement")
ROW = re.compile(r"^\|\s*([A-Z]+\d+)\s*\|(.*)\|\s*$")
CITED = re.compile(r"`(test\w+)`")
DEFINED = re.compile(r"\b(?:def|func|fn|function)\s+(test\w*)")


def config() -> dict:
    with (AZIMUTH / "azimuth.toml").open("rb") as f:
        return tomllib.load(f).get("rules", {})


def rows() -> list[tuple[str, str]]:
    """(ID, the "Enforced by" cell) of every rule row. The cell is the last one of the row."""
    found = []
    for line in RULES.read_text().splitlines():
        m = ROW.match(line)
        if m:
            found.append((m.group(1), re.split(r"(?<!\\)\|", m.group(2))[-1].strip()))
    return found


def tracked() -> list[Path]:
    """The files git tracks; every file when this is not a git repository."""
    out = subprocess.run(["git", "ls-files", "-z"], cwd=REPO, capture_output=True, text=True)
    if out.returncode == 0:
        return [REPO / p for p in out.stdout.split("\0") if p]
    return [p for p in REPO.rglob("*") if p.is_file() and ".git" not in p.parts]


def test_files(globs: list[str]) -> list[Path]:
    """Where a cited test is looked for: the `tests` globs, or every tracked file but this folder."""
    if globs:
        return sorted({p for g in globs for p in REPO.glob(g) if p.is_file()})
    return [p for p in tracked() if AZIMUTH not in p.parents]


def text_of(path: Path) -> str:
    try:
        return path.read_text()
    except (OSError, UnicodeDecodeError):
        return ""


def problems() -> list[str]:
    cfg = config()
    found, seen = [], set()
    cited: dict[str, str] = {}
    for rule, enforced in rows():
        if rule in seen:
            found.append(f"{rule}: two rows have this ID")
        seen.add(rule)
        if not enforced.lower().startswith(LADDER):
            found.append(f"{rule}: \"Enforced by\" must start with Lint, Test, Hook, CI, Review question or Judgement")
        elif enforced.lower().startswith(("lint", "test")) and not re.search(r"`[^`]+`", enforced):
            found.append(f"{rule}: \"{enforced.split(':')[0].strip()}\" names nothing: put the test or the lint rule "
                         "in backticks after it, or say Judgement until one exists")
        cited.update({name: rule for name in CITED.findall(enforced)})
    sources = "\n".join(text_of(p) for p in test_files(cfg.get("tests", []))) if cited else ""
    for name, rule in cited.items():
        if not re.search(rf"\b{re.escape(name)}\b", sources):
            found.append(f"{rule}: cites the test `{name}`, which does not exist")
    for pattern in cfg.get("rule_tests", []):
        for path in sorted(REPO.glob(pattern)):
            for name in DEFINED.findall(text_of(path)):
                if name not in cited:
                    found.append(f"{path.relative_to(REPO)}: `{name}` is a rule test that no row of RULES.md cites")
    return found


if __name__ == "__main__":
    found = problems()
    print("\n".join(found) or "rules check passed")
    sys.exit(1 if found else 0)
