"""Runs the ticket scripts on a throwaway repo, with a fake `gh` on PATH that logs its calls."""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[1] / "templates/azimuth"
FAKE_GH = """#!/bin/sh
printf '%s\\n' "$*" >> "$GH_LOG"
case "$1 $2" in
  "repo view") [ -z "$GH_NO_REPO" ] && echo "${GH_VISIBILITY:-PRIVATE}" ;;
  "issue create") echo https://github.com/o/r/issues/7 ;;
  "issue view") cat "$GH_VIEW" ;;
  "issue list") cat "$GH_LIST" 2>/dev/null ;;
esac
"""


class Tickets(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        self.azimuth = self.repo / ".skills/azimuth"
        shutil.copytree(TEMPLATES, self.azimuth, ignore=shutil.ignore_patterns("__pycache__"))
        (self.azimuth / "azimuth.toml").write_text('source_roots = ["src"]\n')
        (self.repo / "src/pkg").mkdir(parents=True)
        (self.repo / "src/pkg/a.py").write_text("")
        (self.repo / "top.py").write_text("")
        bin_dir = Path(tmp.name) / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text(FAKE_GH)
        gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
        self.log = Path(tmp.name) / "gh.log"
        self.view = Path(tmp.name) / "view.json"
        self.env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "GH_LOG": str(self.log),
                    "GH_VIEW": str(self.view), "GH_LIST": str(Path(tmp.name) / "list.json")}

    def run_script(self, name, *args, **env):
        return subprocess.run([sys.executable, str(self.azimuth / "tools" / f"{name}_ticket.py"), *args],
                              cwd=self.repo, env={**self.env, **env}, capture_output=True, text=True)

    def calls(self):
        return self.log.read_text() if self.log.exists() else ""

    def ideas(self):
        return (self.azimuth / "tickets/ideas.md").read_text()

    def open_idea(self):
        out = self.run_script("open", "idea", "try x", "top.py")
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout.strip()

    def view_issue(self, labels):
        body = "**Where:** `top.py`\n\n### Observed\nit broke\n\n> **Lead, not fact.**"
        self.view.write_text(json.dumps({"body": body, "title": "t", "labels": [{"name": n} for n in labels]}))

    def test_idea_gets_row_and_4_char_id(self):
        tid = self.open_idea()
        self.assertRegex(tid, r"^[0-9a-z]{4}$")
        self.assertIn(f"| `{tid}` |", self.ideas())
        self.assertIn("try x", self.ideas())
        self.assertEqual(self.calls(), "")

    def test_issue_has_sections_and_labels(self):
        out = self.run_script("open", "wanted", "it broke", "top.py", "--repro", "run it", "--cause", "a guess")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)
        calls = self.calls()
        for needle in ("### Observed", "### Reproduce", "### Suspected cause", "Prio:WANTED,needs-triage", "Lead, not fact"):
            self.assertIn(needle, calls)

    def test_an_issue_on_a_public_repository_waits_for_a_yes(self):
        out = self.run_script("open", "wanted", "it broke", "top.py", GH_VISIBILITY="PUBLIC")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("--approved", out.stderr)
        self.assertNotIn("issue create", self.calls())
        out = self.run_script("open", "wanted", "it broke", "top.py", "--approved", GH_VISIBILITY="PUBLIC")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)

    def test_the_setting_decides_when_an_issue_waits(self):
        toml = self.azimuth / "azimuth.toml"
        toml.write_text('[tickets]\nauto_file_issues = "never"\n')
        self.assertNotEqual(self.run_script("open", "wanted", "it broke", "top.py").returncode, 0)
        toml.write_text('[tickets]\nauto_file_issues = "always"\n')
        out = self.run_script("open", "wanted", "it broke", "top.py", GH_VISIBILITY="PUBLIC")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)

    def test_an_idea_raised_to_an_issue_waits_for_a_yes_too(self):
        tid = self.open_idea()
        out = self.run_script("edit", tid, "--tier", "wanted", GH_VISIBILITY="PUBLIC")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(tid, self.ideas())
        out = self.run_script("edit", tid, "--tier", "wanted", "--approved", GH_VISIBILITY="PUBLIC")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)

    def test_high_is_a_tier_between_critical_and_wanted(self):
        out = self.run_script("open", "high", "it is slow", "top.py")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)
        self.assertIn("Prio:HIGH,needs-triage", self.calls())
        sys.path.insert(0, str(TEMPLATES / "tools"))
        try:
            from open_ticket import ISSUE_TIERS
        finally:
            sys.path.pop(0)
        self.assertEqual(ISSUE_TIERS, ["critical", "high", "wanted", "minor"])

    def test_retiering_to_high_removes_the_old_tier(self):
        self.view_issue(["Prio:WANTED", "needs-triage"])
        self.assertEqual(self.run_script("edit", "#7", "--tier", "high").returncode, 0)
        self.assertIn("--add-label Prio:HIGH --remove-label Prio:WANTED", self.calls())

    def open_issues(self, *issues):
        Path(self.env["GH_LIST"]).write_text(json.dumps([{"number": n, "title": t, "body": b} for n, t, b in issues]))

    def test_an_issue_with_a_similar_title_is_not_opened_twice(self):
        self.open_issues((3, "The parser drops the last line", "**Where:** `top.py`"), (4, "Slow start", ""))
        out = self.run_script("open", "wanted", "the parser drops the last line.", "top.py")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("#3", out.stderr)
        self.assertIn("gh issue comment 3", out.stderr)
        self.assertNotIn("issue create", self.calls())

    def test_an_issue_with_the_same_error_text_is_not_opened_twice(self):
        self.open_issues((5, "Crash on load", "### Observed\nKeyError: 'bind_pose' in load_rig() at line 40"))
        out = self.run_script("open", "critical", "Import fails.\nKeyError: 'bind_pose' in load_rig() at line 40", "top.py",
                              "--title", "Import fails on a new rig")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("#5", out.stderr)

    def test_new_opens_the_issue_beside_a_similar_one(self):
        self.open_issues((3, "The parser drops the last line", ""))
        out = self.run_script("open", "wanted", "the parser drops the last line.", "top.py", "--new")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)

    def test_a_different_issue_opens(self):
        self.open_issues((3, "The parser drops the last line", "x"))
        out = self.run_script("open", "wanted", "it broke", "top.py")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)

    def test_where_path_resolves_through_source_roots(self):
        out = self.run_script("open", "idea", "x", "pkg/a.py")
        self.assertEqual(out.returncode, 0, out.stderr)

    def test_unknown_path_rejected(self):
        out = self.run_script("open", "idea", "x", "nope.py")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("nope.py", out.stderr)
        self.assertIn("not found", out.stderr)

    def test_verified_moves_the_issue_to_the_state_the_triage_reached(self):
        self.view_issue(["needs-triage", "Prio:WANTED"])
        out = self.run_script("edit", "#7", "--verified", "red test", "--state", "ready-for-agent")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Verified:** red test", self.calls())
        self.assertIn("issue edit 7 --add-label ready-for-agent --remove-label needs-triage", self.calls())

    def test_verified_without_a_state_keeps_the_work_state_and_says_so(self):
        self.view_issue(["needs-triage"])
        out = self.run_script("edit", "#7", "--verified", "red test")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Verified:** red test", self.calls())
        self.assertNotIn("--remove-label", self.calls())
        self.assertIn("work state unchanged", out.stderr)

    def test_verified_is_refused_where_it_would_be_ignored(self):
        self.view_issue(["needs-triage"])
        out = self.run_script("edit", "#7", "--verified", "red test", "--tier", "idea")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("would be ignored", out.stderr)
        self.assertEqual(self.calls(), "")

    def test_verified_to_a_human_needs_the_question(self):
        self.view_issue(["needs-triage"])
        out = self.run_script("edit", "#7", "--verified", "red test", "--state", "ready-for-human")
        self.assertNotEqual(out.returncode, 0)
        self.assertEqual(self.calls(), "")

    def test_close_issue_requires_comment(self):
        self.assertNotEqual(self.run_script("close", "#7").returncode, 0)
        self.assertEqual(self.calls(), "")
        self.assertEqual(self.run_script("close", "#7", "--comment", "wrong").returncode, 0)
        self.assertIn("issue close 7 --reason not planned", self.calls())

    def test_close_as_completed_must_be_asked_for(self):
        self.assertEqual(self.run_script("close", "#7", "--reason", "completed", "--comment", "fixed in abc").returncode, 0)
        self.assertIn("issue close 7 --reason completed", self.calls())

    def test_close_idea_removes_row(self):
        tid = self.open_idea()
        self.assertEqual(self.run_script("close", tid).returncode, 0)
        self.assertNotIn(tid, self.ideas())

    def test_tier_move_idea_to_issue_opens_and_closes(self):
        tid = self.open_idea()
        out = self.run_script("edit", tid, "--tier", "minor")
        self.assertEqual(out.stdout.strip(), "#7", out.stderr)
        self.assertIn("Prio:MINOR", self.calls())
        self.assertNotIn(f"| `{tid}` |", self.ideas())

    def test_issue_tier_without_github_refuses_clearly(self):
        out = self.run_script("open", "wanted", "it broke", "top.py", GH_NO_REPO="1")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("only ideas", out.stderr)
        self.assertNotIn("issue create", self.calls())

    def test_idea_works_without_github(self):
        out = self.run_script("open", "idea", "x", "top.py", GH_NO_REPO="1", PATH="/usr/bin:/bin")
        self.assertEqual(out.returncode, 0, out.stderr)


if __name__ == "__main__":
    unittest.main()
