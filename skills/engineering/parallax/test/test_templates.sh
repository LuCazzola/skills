#!/usr/bin/env bash
# Fills the templates into a throwaway Python repo and runs the docs check and a real strict build.
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
TMP=$(mktemp -d); LOG=$(mktemp); trap 'rm -rf "$TMP" "$LOG"' EXIT
cp -r "$HERE/templates/." "$TMP/"
cd "$TMP"
rm -f CLAUDE-stub.md
find . -name __pycache__ -prune -exec rm -rf {} +
grep -rlE '\{\{(site_name|repo_url|source_root|default_branch)\}\}' . | xargs sed -i \
  -e 's/{{default_branch}}/trunk/g' -e 's/{{site_name}}/Fixture/g' -e 's#{{repo_url}}#https://github.com/o/fixture#g' -e 's/{{source_root}}/src/g'
D=docs/parallax; PG=$D/pages
mkdir -p src/fixture $PG/api/fixture docs/parallax/notes
printf '"""Fixture."""\n' > src/fixture/__init__.py
# A signature too long for one line: mkdocstrings formats it, which needs ruff from the pins.
printf 'def run(alpha_parameter: int, beta_parameter: str = "x", gamma_parameter: float = 1.0, delta_parameter: bool = False) -> dict[str, int]:\n    """Run."""\n    return {}\n' > src/fixture/core.py
printf '::: fixture\n\n::: fixture.core\n' > $PG/api/fixture/index.md
printf '# Note\n' > $D/notes/note.md
# azimuth's ideas table, which tools/ideas.py turns into the Ideas page.
mkdir -p .skills/azimuth/tickets
cat > .skills/azimuth/tickets/ideas.md <<'I'
# Ideas

| ID | Noticed | Where | Issue |
|---|---|---|---|
| `ab12` | 2026-12-20 | `src/fixture/core.py` | Let `run` take a seed, so a \| in a cell stays in it. |
| `cd34` | 2026-12-19 | `docs/parallax/mkdocs.yml`, `src/fixture/__init__.py` | Worth checking the nav order. |
I
cat > $PG/user-guide/core.md <<'P'
# Core

Code: `src/fixture/core.py`

```mermaid
classDiagram
    class Run
    cssClass "Run" impl
```
P
sed -i 's#^\(      - What .* is: user-guide/index.md.*\)$#\1\n      - Core: user-guide/core.md#' $D/mkdocs.yml
printf '  - API:\n      - fixture: api/fixture/index.md\n' >> $D/mkdocs.yml
python3 $D/tools/check_docs.py
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -e NO_MKDOCS_2_WARNING=1 -v "$TMP:/repo" -w /repo \
  ghcr.io/astral-sh/uv:0.9.30-python3.12-bookworm-slim \
  uvx --with-requirements docs/parallax/requirements.txt mkdocs build --strict -f docs/parallax/mkdocs.yml -d /repo/site 2>&1 | tee "$LOG"
! grep -q "Formatting signatures requires" "$LOG"
test -f site/agent-guide/index.html
test -f site/api/fixture/index.html
test ! -e site/notes
test ! -e site/tools
test -z "$(find . -maxdepth 1 -type f)"
test "$(ls -A | LC_ALL=C sort | tr '\n' ' ')" = ".github .skills docs site src "
grep -q 'stylesheets/extra.css' site/index.html
grep -q 'javascripts/mermaid.js' site/index.html
grep -q 'mermaid-diagram' site/user-guide/core/index.html
grep -q 'cssClass' site/user-guide/core/index.html
grep -q 'class="px-next"' site/index.html            # the next-page band
grep -q 'Next chapter' site/user-guide/index.html      # inside the User Guide it names a chapter
grep -q 'stylesheets/palette.css' site/index.html
grep -q 'id="idea-ab12"' site/ideas/index.html         # one card per idea, from azimuth's table
grep -q 'a | in a cell' site/ideas/index.html
grep -q 'Ideas · 2' site/index.html && grep -q 'What Fixture is' site/index.html                   # the menu entry carries the count
grep -q 'branches: \[trunk\]' .github/workflows/docs.yml
grep -q 'pull_request' .github/workflows/docs.yml
python3 - <<'P'
import tomllib, sys
cfg = tomllib.load(open("docs/parallax/parallax.toml", "rb"))
P
echo "templates ok"
