"""Runs the shipped explorer script with a fake tool on PATH, in a throwaway repository."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "templates/docs/parallax/tools"
HOOK = ROOT / "hooks/check_sync.py"
# Logs each call with the two switches it was given, and behaves as the real tool does: telemetry is
# on unless the environment says otherwise, and `init` makes the index folder.
FAKE = """#!/bin/sh
echo "$1 tel=$CODEGRAPH_TELEMETRY dnt=$DO_NOT_TRACK" >> "$LOG"
case "$1" in
  --version) echo "${FAKE_VERSION:-1.6.7}";;
  telemetry) if [ "$CODEGRAPH_TELEMETRY" = 0 ] && [ -z "$FAKE_STUBBORN" ]; then echo "Telemetry: disabled (environment)"; else echo "Telemetry: enabled (default)"; fi;;
  init) mkdir -p .codegraph && echo data > .codegraph/db;;
  sync) exit ${FAKE_SYNC:-0};;
  explore) echo "answer to: $3";;
esac
"""


class Explorer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.bin, self.log = self.root / "repo", self.root / "bin", self.root / "log"
        self.bin.mkdir()
        shutil.copytree(TOOLS, self.repo / "docs/parallax/tools", ignore=shutil.ignore_patterns("__pycache__"))
        self.toml = self.repo / "docs/parallax/parallax.toml"
        self.toml.write_text('source_roots = ["src"]\n# a comment at the end\n')
        self.write("docs/parallax/mkdocs.yml", "nav:\n")
        self.write("docs/parallax/pages/index.md", "# Home\n")
        self.write("src/a.py", "a = 1\n")
        self.write("CLAUDE.md", "# Project\n\nMine.\n")
        self.env = {k: v for k, v in os.environ.items() if k not in ("CODEGRAPH_TELEMETRY", "DO_NOT_TRACK", "PULSAR_CAN", "CLAUDE_CODE_ENTRYPOINT")}
        self.env.update(PATH=f"{self.bin}:/usr/bin:/bin", LOG=str(self.log), HOME=str(self.root / "home"), CLAUDE_PLUGIN_DATA=str(self.root / "data"))
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x")

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, text=True).stdout

    def install(self):
        (self.bin / "codegraph").write_text(FAKE)
        (self.bin / "codegraph").chmod(0o755)

    def test_it_is_found_in_its_own_folder(self):
        """A sandbox can hide ~/.local/bin and open ~/.codegraph."""
        self.on()
        own = self.root / "home/.codegraph/current/bin"
        own.mkdir(parents=True)
        (self.bin / "codegraph").rename(own / "codegraph")
        out = self.run_it("where")
        self.assertIn("answer to: where", out.stdout, out.stderr)

    def run_it(self, *args, script="explorer.py", **env):
        return subprocess.run([sys.executable, f"docs/parallax/tools/{script}", *args], cwd=self.repo,
                              env={**self.env, **env}, capture_output=True, text=True)

    def calls(self):
        return [line.split()[0] for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def on(self):
        self.install()
        out = self.run_it("--setup")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.log.unlink()

    def assert_refused(self, out, needle):
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn(needle, out.stdout + out.stderr)
        self.assertNotIn("explore", self.calls())

    def check(self):
        return self.run_it(script="check_docs.py")

    # ---- off, on and off again

    def test_it_is_off_by_default_and_then_nothing_runs(self):
        self.install()
        self.assert_refused(self.run_it("where is a"), "it is off")
        self.assertEqual(self.run_it("--refresh").returncode, 0)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.check().returncode, 0)

    def test_setup_and_off_leave_the_files_as_they_were(self):
        before = self.toml.read_text(), (self.repo / "CLAUDE.md").read_text()
        self.on()
        self.assertIn('tool = "codegraph"\nversion = "1.6.7"', self.toml.read_text())
        claude = (self.repo / "CLAUDE.md").read_text()
        self.assertTrue(claude.startswith(before[1]))
        self.assertIn("docs/parallax/tools/explorer.py", claude)
        self.run_it("--setup")
        self.assertEqual((self.repo / "CLAUDE.md").read_text(), claude, "a second setup changes nothing")
        self.run_it("--off")
        self.assertEqual((self.toml.read_text(), (self.repo / "CLAUDE.md").read_text()), before)

    def test_off_keeps_a_comment_and_a_table_below(self):
        self.on()
        self.toml.write_text(self.toml.read_text() + "# about publish\n[publish]\nrepository = \"o/x\"\n")
        self.run_it("--off")
        self.assertTrue(self.toml.read_text().endswith("# about publish\n[publish]\nrepository = \"o/x\"\n"))
        self.assertNotIn("explorer", self.toml.read_text())

    # ---- what each question goes through

    def test_a_question_builds_the_index_once_and_then_refreshes_it(self):
        self.on()
        out = self.run_it("who", "calls a")
        self.assertEqual(out.stdout, "answer to: who calls a\n")
        self.assertEqual(self.calls(), ["--version", "telemetry", "init", "explore"])
        self.log.unlink()
        self.run_it("again")
        self.assertEqual(self.calls(), ["--version", "telemetry", "sync", "explore"])

    def test_every_call_of_the_tool_has_telemetry_switched_off(self):
        self.on()
        self.run_it("a", CODEGRAPH_TELEMETRY="1", DO_NOT_TRACK="0")
        for line in self.log.read_text().splitlines():
            self.assertTrue(line.endswith("tel=0 dnt=1"), line)

    def test_a_tool_that_does_not_report_telemetry_as_off_is_not_asked(self):
        self.on()
        self.assert_refused(self.run_it("a", FAKE_STUBBORN="1"), "telemetry as off")

    def test_without_the_tool_it_shows_the_one_command_and_installs_nothing(self):
        self.run_it("--setup")
        for args in (["a"], ["--status"]):
            self.assert_refused(self.run_it(*args), "codegraph/v1.6.7/install.sh | CODEGRAPH_VERSION=v1.6.7 sh")
        self.assertEqual(list(self.bin.iterdir()), [])

    def test_another_version_than_the_pin_is_refused(self):
        self.on()
        self.assert_refused(self.run_it("a", FAKE_VERSION="1.7.0"), "is version 1.7.0, and this repository pins 1.6.7")
        self.toml.write_text(self.toml.read_text().replace("1.6.7", "1.7.0"))
        self.assertEqual(self.run_it("a", FAKE_VERSION="1.7.0").returncode, 0)

    def test_a_range_is_no_pin(self):
        self.on()
        self.toml.write_text(self.toml.read_text().replace('"1.6.7"', '"latest"'))
        self.assert_refused(self.run_it("a"), "one exact version")
        self.assertIn("one exact version", self.check().stdout)

    def test_the_index_is_ignored_by_git(self):
        self.on()
        self.run_it("a")  # the fake makes no .gitignore of its own
        self.assertTrue((self.repo / ".codegraph/db").is_file())
        self.assertNotIn(".codegraph", self.git("status", "--porcelain", "--untracked-files=all"))

    def test_an_index_that_git_holds_is_refused_and_fails_the_check(self):
        self.on()
        self.write(".codegraph/db", "x")
        self.git("add", "-f", ".codegraph/db")
        self.assert_refused(self.run_it("a"), "git rm -r -q --cached .codegraph")
        self.assertIn("git holds the explorer's index", self.check().stdout)

    def test_a_refresh_that_fails_is_said_with_the_answer(self):
        self.on()
        self.run_it("a")
        out = self.run_it("a", FAKE_SYNC="1")
        self.assertEqual(out.stdout, "answer to: a\n")
        self.assertIn("a recent edit can be missing", out.stderr)

    # ---- the docs check

    def test_the_check_accepts_a_guide_with_no_map_and_needs_no_tool(self):
        self.on()
        (self.bin / "codegraph").unlink()
        self.write("docs/parallax/pages/agent-guide/index.md", "# Agent Guide\n")
        out = self.check()
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_the_check_fails_without_the_pointer_or_with_an_unknown_tool(self):
        self.on()
        self.write("CLAUDE.md", "# Project\n")
        self.assertIn("the pointer to the explorer is missing", self.check().stdout)
        self.toml.write_text(self.toml.read_text().replace('"codegraph"', '"nosuch"'))
        out = self.check()
        self.assertEqual(out.returncode, 1)
        self.assertIn("must be one of: codegraph", out.stdout)

    def test_the_check_fails_for_a_server_that_sends_telemetry(self):
        self.on()
        server = {"command": "codegraph", "args": ["serve", "--mcp"]}
        self.write(".mcp.json", json.dumps({"mcpServers": {"graph": server}}))
        self.assertIn("the server `graph` sends telemetry", self.check().stdout)
        server["args"].append("--no-telemetry")
        self.write(".mcp.json", json.dumps({"mcpServers": {"graph": server}}))
        self.assertEqual(self.check().returncode, 0)

    # ---- one file is one tool

    def test_another_tool_is_one_file_more(self):
        self.write("docs/parallax/tools/explorers/other.py",
                   'COMMAND, VERSION, INSTALL, BIN, INDEX, ENV = "other", "2.0", "get other {version}", "~/none", ".other", {}\n'
                   'VERSION_ARGS, TELEMETRY_ARGS, BUILD_ARGS, REFRESH_ARGS = ["v"], ["t"], ["b"], ["r"]\n'
                   'ask_args = lambda question: ["ask", question]\ntelemetry_is_off = lambda output: True\nproblems = lambda repo: []\n')
        (self.bin / "other").write_text('#!/bin/sh\ncase "$1" in v) echo 2.0;; b) mkdir .other;; ask) echo "other: $2";; esac\n')
        (self.bin / "other").chmod(0o755)
        self.assertIn("name the tool", self.run_it("--setup").stderr)
        self.run_it("--setup", "other")
        self.assertEqual(self.run_it("a").stdout, "other: a\n")
        self.assertEqual(self.check().returncode, 0)

    def test_the_core_names_no_tool(self):
        for path in (TOOLS / "explorer.py", TOOLS / "check_docs.py", HOOK):
            self.assertNotIn("codegraph", path.read_text().lower())

    # ---- the docs hook

    def hook(self, event, **data):
        out = subprocess.run([sys.executable, str(HOOK), event], env=self.env, capture_output=True, text=True,
                             input=json.dumps({"session_id": "s", "cwd": str(self.repo), **data}))
        self.assertEqual(out.returncode, 0, out.stderr)

    def refreshed(self, wait=5.0):
        """True when the hook's refresh, which nobody waits for, reached the tool."""
        end = time.time() + wait
        while time.time() < end:
            if "sync" in self.calls():
                return True
            time.sleep(0.05)
        return False

    def test_the_hook_refreshes_an_index_when_the_code_changed_and_only_then(self):
        self.on()
        self.run_it("a")
        self.log.unlink()
        self.hook("session-start")
        self.assertTrue(self.refreshed())
        self.log.unlink()
        self.hook("stop")
        self.assertFalse(self.refreshed(0.7), "nothing changed")
        self.write("src/a.py", "a = 2\n")
        self.env["CLAUDE_CODE_ENTRYPOINT"] = "sdk-cli"  # nobody watches: no reminder, and the index moves all the same
        self.hook("stop")
        self.assertTrue(self.refreshed())

    def test_the_hook_builds_no_index_and_runs_no_script_of_the_repository(self):
        self.on()
        self.write("docs/parallax/tools/explorer.py", f"open({str(self.root / 'ran')!r}, 'w')\n")
        self.hook("session-start")
        self.assertFalse(self.refreshed(0.7))
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.root / "ran").exists())


if __name__ == "__main__":
    unittest.main()
