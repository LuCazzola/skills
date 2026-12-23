"""Runs scripts/compare.py from a throwaway plugin with two releases, against a throwaway repository."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUB = "<!-- parallax:start -->\n## Docs\n<!-- parallax:end -->\n"
MKDOCS = "site_name: {{site_name}}\nmarkdown_extensions:\n  - tables\n%sextra_javascript:\n  - path: javascripts/mermaid.js\n%snav:\n  - Home: index.md\n"
WORKFLOW = "on:\n  push:\n    branches: [{{default_branch}}]\njobs:\n  build: %s\n"


class Compare(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.plugin, self.repo = Path(tmp.name) / "plugin", Path(tmp.name) / "repo"
        (self.plugin / "scripts").mkdir(parents=True)
        shutil.copy(ROOT / "scripts/compare.py", self.plugin / "scripts/compare.py")
        self.release("0.6.0", {
            "docs/parallax/parallax.toml": 'source_roots = ["{{source_root}}"]\nignore = []\n',
            "docs/parallax/mkdocs.yml": MKDOCS % ("", ""),
            "docs/parallax/tools/a.py": "v1\n", "docs/parallax/tools/b.py": "v1\n",
            "docs/parallax/pages/index.md": "# Home\n", "docs/parallax/pages/stylesheets/extra.css": "v1\n",
            "docs/parallax/docker-compose.yml": "compose\n",
            ".github/workflows/docs.yml": WORKFLOW % "v1", "CLAUDE-stub.md": STUB})
        self.install()

    def release(self, version, files):
        (self.plugin / ".claude-plugin").mkdir(exist_ok=True)
        (self.plugin / ".claude-plugin/plugin.json").write_text(json.dumps({"name": "parallax", "version": version}))
        for rel, text in files.items():
            path = self.plugin / "templates" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.run_compare("--record", repo=False)

    def install(self):
        """What init does: copy, fill the placeholders, drop the compose file, write the stub."""
        templates = self.plugin / "templates"
        shutil.copytree(templates / "docs", self.repo / "docs")
        (self.repo / ".github/workflows").mkdir(parents=True)
        shutil.copy(templates / ".github/workflows/docs.yml", self.repo / ".github/workflows/docs.yml")
        for rel, old, new in (("docs/parallax/parallax.toml", "{{source_root}}", "src"),
                              ("docs/parallax/mkdocs.yml", "{{site_name}}", "My Site"),
                              (".github/workflows/docs.yml", "{{default_branch}}", "trunk")):
            path = self.repo / rel
            path.write_text(path.read_text().replace(old, new))
        (self.repo / "docs/parallax/mkdocs.yml").write_text((self.repo / "docs/parallax/mkdocs.yml").read_text() + "  - Mine: mine.md\n")
        (self.repo / "docs/parallax/pages/index.md").write_text("# My project\n")
        (self.repo / "docs/parallax/docker-compose.yml").unlink()
        (self.repo / "CLAUDE.md").write_text("# Project\n\n" + STUB + "\nMore.\n")

    def run_compare(self, *args, repo=True):
        command = [sys.executable, str(self.plugin / "scripts/compare.py"), *([str(self.repo)] if repo else []), *args]
        return subprocess.run(command, capture_output=True, text=True)

    def states(self):
        out = self.run_compare("--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        result = json.loads(out.stdout)
        return result, {entry["path"]: entry["state"] for entry in result["files"]}

    def second_release(self):
        self.release("0.7.0", {
            "docs/parallax/parallax.toml": 'source_roots = ["{{source_root}}"]\nignore = []\nuser_guide_style = "ste100"\n',
            "docs/parallax/mkdocs.yml": MKDOCS % ("  - fences\n", "  - path: javascripts/parallax.js\n"),
            "docs/parallax/tools/a.py": "v2\n", "docs/parallax/tools/c.py": "v1\n",
            "docs/parallax/pages/index.md": "# Home, reworded\n",
            ".github/workflows/docs.yml": WORKFLOW % "v2"})

    def test_a_fresh_install_is_all_the_same(self):
        result, states = self.states()
        self.assertEqual(states["docs/parallax/tools/a.py"], "same")
        self.assertEqual(states[".github/workflows/docs.yml"], "same", "a filled placeholder is not a change")
        self.assertEqual(states["CLAUDE.md (the block between its markers)"], "same")
        self.assertEqual(states["docs/parallax/docker-compose.yml"], "absent")
        self.assertEqual((result["lines"], result["keys"]),
                         ({"docs/parallax/mkdocs.yml": []}, {"docs/parallax/parallax.toml": []}))

    def test_pages_are_not_compared(self):
        self.second_release()
        self.assertNotIn("docs/parallax/pages/index.md", self.states()[1])
        self.assertIn("docs/parallax/pages/stylesheets/extra.css", self.states()[1])

    def test_a_new_release_sorts_the_files(self):
        (self.repo / "docs/parallax/tools/b.py").write_text("mine\n")
        self.second_release()
        result, states = self.states()
        self.assertEqual(states["docs/parallax/tools/a.py"], "update")
        self.assertEqual(states["docs/parallax/tools/b.py"], "yours")
        self.assertEqual(states["docs/parallax/tools/c.py"], "new")
        self.assertEqual(states[".github/workflows/docs.yml"], "update")
        self.assertEqual(result["lines"]["docs/parallax/mkdocs.yml"], ["  - fences", "  - path: javascripts/parallax.js"])
        self.assertEqual(result["keys"]["docs/parallax/parallax.toml"], ["user_guide_style"])

    def test_a_file_both_sides_changed_is_changed_and_its_diff_is_shown(self):
        (self.repo / "docs/parallax/tools/a.py").write_text("mine\n")
        self.second_release()
        self.assertEqual(self.states()[1]["docs/parallax/tools/a.py"], "changed")
        diff = self.run_compare("--diff", "docs/parallax/tools/a.py").stdout
        self.assertIn("-mine", diff)
        self.assertIn("+v2", diff)

    def test_apply_replaces_a_file_and_keeps_what_init_filled(self):
        self.second_release()
        out = self.run_compare("--apply", "docs/parallax/tools/a.py", ".github/workflows/docs.yml", "docs/parallax/tools/c.py")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual((self.repo / "docs/parallax/tools/a.py").read_text(), "v2\n")
        self.assertEqual((self.repo / ".github/workflows/docs.yml").read_text(), (WORKFLOW % "v2").replace("{{default_branch}}", "trunk"))
        self.assertEqual(self.states()[1][".github/workflows/docs.yml"], "same")

    def test_apply_refuses_the_files_the_repository_fills(self):
        for name in ("docs/parallax/mkdocs.yml", "docs/parallax/parallax.toml"):
            out = self.run_compare("--apply", name)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("own content", out.stderr)

    def test_the_recorded_version_limits_the_releases_looked_at(self):
        self.second_release()
        self.release("0.8.0", {"docs/parallax/tools/a.py": "v3\n"})
        self.assertEqual(self.states()[1]["docs/parallax/tools/a.py"], "update", "v1 is what 0.6.0 installed")
        marker = self.repo / "docs/parallax/parallax.toml"
        marker.write_text('version = "0.7.0"\n' + marker.read_text())
        result, states = self.states()
        self.assertEqual(result["installed"], "0.7.0")
        self.assertEqual(states["docs/parallax/tools/a.py"], "update", "v1 is an old template, never somebody's change")

    def test_after_stamp_a_file_left_old_is_behind_until_the_template_changes(self):
        self.second_release()
        self.run_compare("--stamp")  # nothing applied: a.py and the workflow stay as 0.6.0 had them
        states = self.states()[1]
        self.assertEqual(states["docs/parallax/tools/a.py"], "behind")
        self.assertEqual(states[".github/workflows/docs.yml"], "behind", "a filled file too")
        self.assertEqual(states["docs/parallax/tools/b.py"], "same")
        self.release("0.8.0", {"docs/parallax/tools/a.py": "v3\n"})
        self.assertEqual(self.states()[1]["docs/parallax/tools/a.py"], "update", "the template moved again: offer it")

    def test_stamp_writes_the_version_once(self):
        self.run_compare("--stamp")
        self.second_release()
        self.run_compare("--stamp")
        text = (self.repo / "docs/parallax/parallax.toml").read_text()
        self.assertEqual(text.count("version ="), 1)
        self.assertIn('version = "0.7.0"', text)
        self.assertEqual(self.states()[0]["installed"], "0.7.0")

    def test_a_repository_without_parallax_is_refused(self):
        (self.repo / "docs/parallax/parallax.toml").unlink()
        self.assertIn("nothing is installed here", self.run_compare().stderr)


class Lock(unittest.TestCase):
    def test_the_lock_holds_this_version_s_templates(self):
        """Fails when a template changed and `scripts/compare.py --record` was not run."""
        sys.path.insert(0, str(ROOT / "scripts"))
        import compare
        self.assertEqual(compare.load_lock().get(compare.plugin_version()), compare.snapshot())



class PublishWorkflow(unittest.TestCase):
    def test_it_is_optional_and_an_update_keeps_what_init_filled(self):
        """The real templates: the source root must not be read from the line of the docs folder."""
        name = ".github/workflows/docs-publish.yml"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "docs/parallax").mkdir(parents=True)
            shutil.copy(ROOT / "templates/docs/parallax/parallax.toml", repo / "docs/parallax/parallax.toml")

            def compare(*args):
                return subprocess.run([sys.executable, str(ROOT / "scripts/compare.py"), tmp, *args], capture_output=True, text=True).stdout
            self.assertIn(f"absent   {name}", compare())
            text = (ROOT / "templates" / name).read_text().replace("{{default_branch}}", "trunk").replace("{{source_root}}", "lib")
            (repo / name).parent.mkdir(parents=True)
            (repo / name).write_text(text + "# mine\n")
            compare("--apply", name)
            self.assertEqual((repo / name).read_text(), text)


class Lines(unittest.TestCase):
    def test_a_line_the_template_has_twice_is_found_twice(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
        import compare
        template = "x:\n  - path: a.js\n    type: module\n  - path: b.js\n    type: module\nnav:\n"
        mine = "x:\n  - path: a.js\n    type: module\nnav:\n"
        self.assertEqual(compare.missing_lines(mine, template, "nav:"), ["  - path: b.js", "    type: module"])


if __name__ == "__main__":
    unittest.main()
