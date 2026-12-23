#!/usr/bin/env python3
"""Sends the agent to parallax:sync once per code change. Compares repo state, not tool
calls, so edits made through Bash count. Any error exits 0: a hook must never trap the agent.

It says nothing when the docs moved with the code (docs/ or CLAUDE.md changed in the same
commits or the same working-tree change), and nothing in a session nobody watches: there the
answer to the hook would replace the session's own last message, which is its report.

With an `[explorer]` table in parallax.toml, a change of the code also starts a refresh of the
explorer's index. It runs apart from the hook: nobody waits for it. In a session of a scheduled
agent the hook does nothing at all."""
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

MAX_NAMED = 20
STALE_S = 24 * 3600
# The plugin's own copy: a hook runs no script of the repository it is in.
EXPLORER = Path(__file__).resolve().parents[1] / "templates/docs/parallax/tools/explorer.py"
DELETED = "deleted"
MARKER = "docs/parallax/parallax.toml"
NOT_CODE = {"CLAUDE.md", "AGENTS.md", "README.md", "mkdocs.yml"}
DOCS = ("docs/", "CLAUDE.md")  # a change here, made with the code, is the sync
# Whoever wrote these commits, the docs were not this agent's to follow.
FOREIGN_MOVES = ("checkout:", "rebase", "pull", "merge")


def git(root, *args, check=True):
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                         encoding="utf-8", errors="surrogateescape")
    if check and out.returncode:
        raise RuntimeError(out.stderr)
    return out.stdout


def toplevel(cwd):
    return git(cwd, "rev-parse", "--show-toplevel", check=False).strip() or None


def load_config(root):
    import tomllib  # inside main's try: older Pythons fail open

    marker = Path(root, MARKER)
    if not marker.is_file():
        return None
    with marker.open("rb") as f:
        return tomllib.load(f)


def under(path, patterns):
    """True when a pattern names the path: a glob over the whole path, or a folder above it."""
    return any(fnmatch.fnmatch(path, p) or p.strip("/") in ("", ".") or path.startswith(p.strip("/") + "/")
               for p in patterns)


def is_code(path, cfg, tracked=True):
    """What the docs must follow. With `code` globs in parallax.toml, only those paths. Without
    them, every tracked file outside docs/, and a new file only under a source root: a working
    note left at the top of the working copy is not code."""
    if path.startswith("docs/") or path in NOT_CODE:
        return False
    if any(fnmatch.fnmatch(path, g) or fnmatch.fnmatch(Path(path).name, g) for g in cfg.get("ignore", [])):
        return False
    if cfg.get("code"):
        return under(path, cfg["code"])
    return tracked or under(path, cfg.get("source_roots", []))


def is_docs(path):
    return path.startswith(DOCS[0]) or path == DOCS[1]


def unattended():
    """A headless session (`claude -p`, the SDK): nobody reads a reminder there."""
    return os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk")


def current_head(root):
    return git(root, "rev-parse", "-q", "--verify", "HEAD", check=False).strip()


def dirty_paths(root, cfg, docs=False):
    """The changed paths of the working tree that are code; with `docs`, those that are docs."""
    fields = git(root, "status", "--porcelain", "-z", "--untracked-files=all").split("\0")
    paths, i = [], 0
    while i < len(fields) and fields[i]:
        status, path = fields[i][:2], fields[i][3:]
        tracked = status != "??"
        paths.append((path, tracked))
        i += 1
        if "R" in status or "C" in status:  # the original path follows as its own field
            paths.append((fields[i], tracked))
            i += 1
    if docs:
        return sorted(p for p, _ in paths if is_docs(p))
    return sorted(p for p, tracked in paths if is_code(p, cfg, tracked))


def file_hash(root, path):
    full = Path(root, path)
    if not full.is_file():
        return DELETED
    with full.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def committed_paths(root, old, new):
    base = old or git(root, "hash-object", "-t", "tree", os.devnull).strip()
    return [p for p in git(root, "diff", "--name-only", "-z", base, new).split("\0") if p]


def state_path(session_id, root):
    safe = re.sub(r"[^\w-]", "_", session_id)
    digest = hashlib.sha1(str(root).encode()).hexdigest()[:12]
    return Path(os.environ["CLAUDE_PLUGIN_DATA"], "sessions", f"{safe}-{digest}.json")


def save_state(path, head, worktree, docs):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"head": head, "worktree": worktree, "docs": docs}))


def remove_stale(path):
    if path.parent.is_dir():
        cutoff = time.time() - STALE_S
        for f in path.parent.iterdir():
            if f.stat().st_mtime < cutoff:
                f.unlink()


def reason(paths):
    named = sorted(paths)[:MAX_NAMED]
    more = f" (and {len(paths) - len(named)} more)" if len(paths) > len(named) else ""
    return (f"Code changed: {', '.join(named)}{more}. Run parallax:sync so the docs follow it. "
            "If nothing needs updating, say so and stop.")


def refresh_explorer(root, cfg):
    if "explorer" in cfg:
        subprocess.Popen([sys.executable, str(EXPLORER), "--refresh", "--repo", str(root)], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def last_move(root):
    return git(root, "reflog", "-1", "--format=%gs", check=False).strip()


def stop(data, root, cfg, state_file):
    head = current_head(root)
    dirty = dirty_paths(root, cfg)
    worktree = {p: file_hash(root, p) for p in dirty}
    docs = {p: file_hash(root, p) for p in dirty_paths(root, cfg, docs=True)}
    if data.get("stop_hook_active"):
        save_state(state_file, head, worktree, docs)  # what sync did is not a new change
        return
    if not state_file.is_file():
        save_state(state_file, head, worktree, docs)
        return
    state = json.loads(state_file.read_text())
    seen = state["worktree"]
    seen_docs = state.get("docs", {})
    old = state["head"]
    if head != old or worktree != seen:  # also after a pull: the docs are not ours then, the index is
        refresh_explorer(root, cfg)
    changed = {p for p, h in worktree.items() if seen.get(p) != h}
    docs_moved = any(seen_docs.get(p) != h for p, h in docs.items())
    moved = bool(head) and head != old
    if not (moved and last_move(root).startswith(FOREIGN_MOVES)):
        changed |= {p for p, h in seen.items() if p not in worktree and file_hash(root, p) != h}
        if moved:
            base = merge_base(root, old, head) if old else old
            committed = committed_paths(root, base, head)
            changed |= {p for p in committed if is_code(p, cfg) and seen.get(p) != file_hash(root, p)}
            # A commit is judged whole: docs in it moved with its code, also when they were
            # edited in an earlier turn and committed only now.
            docs_moved = docs_moved or any(is_docs(p) for p in committed)
    save_state(state_file, head, worktree, docs)
    if changed and not docs_moved and not unattended():
        # Not {"decision": "block"}: that shows the user a "hook error".
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "Stop",
                                                 "additionalContext": reason(changed)}}))


def merge_base(root, old, new):
    """An amend or reset leaves `old` off `new`'s history: compare from where they split."""
    return git(root, "merge-base", old, new).strip()


def session_start(data, root, cfg, state_file):
    if data.get("source") == "compact":  # same session continuing: keep what it has not synced
        return
    save_state(state_file, current_head(root), {p: file_hash(root, p) for p in dirty_paths(root, cfg)},
               {p: file_hash(root, p) for p in dirty_paths(root, cfg, docs=True)})
    refresh_explorer(root, cfg)


def main():
    # A scheduled agent can be steered, and this runs outside its sandbox. Git here would start any
    # program that a repository made by the session names. The hook has nothing to tell it either.
    if os.environ.get("PULSAR_CAN"):
        return
    data = json.load(sys.stdin)
    root = toplevel(data["cwd"])
    if not root:
        return
    cfg = load_config(root)
    if cfg is None:
        return
    state_file = state_path(data["session_id"], root)
    remove_stale(state_file)
    {"session-start": session_start, "stop": stop}[sys.argv[1]](data, root, cfg, state_file)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
