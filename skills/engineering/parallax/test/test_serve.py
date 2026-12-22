"""Runs the shipped site script with fake tools on PATH, in a throwaway repo layout."""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "templates/docs/parallax"
FAKE = '#!/bin/sh\nprintf "%s\\n" "$0 $*" >> "$TOOL_LOG"\n'


class Serve(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.parallax = self.root / "repo/docs/parallax"
        (self.parallax / "tools").mkdir(parents=True)
        shutil.copy(TEMPLATE / "tools/serve.py", self.parallax / "tools")
        shutil.copy(TEMPLATE / "tools/ideas.py", self.parallax / "tools")
        (self.parallax / "pages").mkdir()
        (self.parallax / "requirements.txt").write_text("")
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.log = self.root / "tools.log"

    def fake(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(FAKE)
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    def run_script(self, *args, cwd=None, **extra_env):
        env = {k: v for k, v in os.environ.items() if k != "UV_TOOL_DIR"}
        env.update(PATH=f"{self.bin}:/usr/bin:/bin", TOOL_LOG=str(self.log), **extra_env)
        return subprocess.run([sys.executable, str(self.parallax / "tools/serve.py"), *args],
                              cwd=cwd or self.root / "repo", env=env, capture_output=True, text=True)

    def calls(self):
        return self.log.read_text() if self.log.exists() else ""

    def no_system_uvx(self):
        if shutil.which("uvx", path="/usr/bin:/bin"):
            self.skipTest("uvx installed system-wide")

    def test_uses_uvx_when_present(self):
        self.fake(self.bin / "uvx")
        self.assertEqual(self.run_script().returncode, 0)
        calls = self.calls()
        self.assertIn("--with-requirements", calls)
        self.assertIn(str(self.parallax / "requirements.txt"), calls)
        self.assertIn("zensical serve -f", calls)
        self.assertIn(str(self.parallax / "mkdocs.yml"), calls)
        self.assertFalse((self.parallax / ".venv").exists())

    def fake_uvx_that_builds(self):
        """A uvx that logs its call and leaves a built site where Zensical puts it."""
        (self.bin / "uvx").write_text('#!/bin/sh\nprintf "%s\\n" "$0 $*" >> "$TOOL_LOG"\n'
                                      f'mkdir -p "{self.parallax}/site" && echo built > "{self.parallax}/site/index.html"\n')
        (self.bin / "uvx").chmod(0o755)

    def test_build_flag_runs_a_strict_clean_build(self):
        self.fake_uvx_that_builds()
        out = self.run_script("--build")
        self.assertIn("zensical build --strict --clean -f", self.calls())
        self.assertIn("site: ", out.stdout)

    def test_the_site_moves_to_the_folder_given_with_d(self):
        self.fake_uvx_that_builds()
        target = self.root / "out/site"
        self.run_script("--build", "-d", str(target))
        self.assertNotIn(" -d ", self.calls())  # Zensical has no -d: the script moves the site
        self.assertEqual((target / "index.html").read_text(), "built\n")
        self.assertFalse((self.parallax / "site").exists())

    def test_other_arguments_are_passed_on(self):
        self.fake(self.bin / "uvx")
        self.run_script("-a", "localhost:9000")
        self.assertIn("serve -f " + str(self.parallax / "mkdocs.yml") + " -a localhost:9000", self.calls())

    def test_the_ideas_page_is_written_first_when_azimuth_has_a_table(self):
        self.fake(self.bin / "uvx")
        table = self.root / "repo/.skills/azimuth/tickets/ideas.md"
        table.parent.mkdir(parents=True)
        table.write_text("| ID | Noticed | Where | Issue |\n|---|---|---|---|\n| `ab12` | 2026-12-22 | `src/a.py` | An idea. |\n")
        self.run_script()
        self.assertIn("  - id: idea-ab12", (self.parallax / "pages/ideas.md").read_text())

    def test_without_azimuth_no_ideas_page_is_written(self):
        self.fake(self.bin / "uvx")
        self.run_script()
        self.assertFalse((self.parallax / "pages/ideas.md").exists())

    def test_works_from_any_folder(self):
        self.fake(self.bin / "uvx")
        self.assertEqual(self.run_script(cwd=self.root).returncode, 0)

    def test_without_uvx_builds_a_private_venv_once(self):
        self.no_system_uvx()
        out = self.run_script()
        self.assertTrue((self.parallax / ".venv/requirements.txt").is_file(), out.stderr)
        self.fake(self.parallax / ".venv/bin/zensical")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertIn(".venv/bin/zensical serve", self.calls())

    def test_changed_pins_rebuild_the_venv(self):
        self.no_system_uvx()
        self.run_script()
        self.fake(self.parallax / ".venv/bin/zensical")
        (self.parallax / "requirements.txt").write_text("# changed\n")
        self.run_script()
        self.assertFalse((self.parallax / ".venv/bin/zensical").exists())

    def fake_uvx_that_logs_its_tool_folder(self):
        (self.bin / "uvx").write_text('#!/bin/sh\nprintf "tools=%s\\n" "$UV_TOOL_DIR" >> "$TOOL_LOG"\n')
        (self.bin / "uvx").chmod(0o755)

    def test_uvx_gets_a_tool_folder_inside_the_docs_folder(self):
        self.fake_uvx_that_logs_its_tool_folder()
        self.run_script("--build")
        self.assertIn(f"tools={self.parallax / '.uv-tools'}\n", self.calls())

    def test_a_tool_folder_the_caller_set_is_kept(self):
        self.fake_uvx_that_logs_its_tool_folder()
        self.run_script("--build", UV_TOOL_DIR="/elsewhere/tools")
        self.assertIn("tools=/elsewhere/tools\n", self.calls())

    def test_the_tool_folder_and_the_generated_page_are_ignored_by_git(self):
        ignored = (TEMPLATE / ".gitignore").read_text().split()
        self.assertIn(".uv-tools/", ignored)
        self.assertIn("pages/ideas.md", ignored)

    def test_failure_exit_code_is_passed_on(self):
        (self.bin / "uvx").write_text("#!/bin/sh\nexit 3\n")
        (self.bin / "uvx").chmod(0o755)
        self.assertEqual(self.run_script().returncode, 3)


if __name__ == "__main__":
    unittest.main()
