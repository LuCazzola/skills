"""Runs scripts/compare.py from a throwaway plugin with two releases, against a throwaway repository."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = "| ID | Rule | Why | Enforced by |\n|---|---|---|---|\n| T1 | Test first. | Why. | Judgement |\n| D4 | {d4} | Why. | Judgement |\n{more}"
STUB = "<!-- azimuth:start -->\n## Development\n<!-- azimuth:end -->\n"


class Compare(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.plugin, self.repo = Path(tmp.name) / "plugin", Path(tmp.name) / "repo"
        (self.plugin / "scripts").mkdir(parents=True)
        shutil.copy(ROOT / "scripts/compare.py", self.plugin / "scripts/compare.py")
        self.release("0.1.0", {
            "azimuth/azimuth.toml": '[labels]\nready-for-human = "ready-for-human"\n',
            "azimuth/RULES.md": RULES.format(d4="Stop and ask.", more=""),
            "azimuth/tools/a.py": "v1\n", "azimuth/tools/b.py": "v1\n", "azimuth/tickets/ideas.md": "| ID |\n",
            "githooks/pre-push": "hook\n", "github/ISSUE_TEMPLATE/bug.md": "bug\n",
            "github/pull_request_template.md": "pr\n", "CLAUDE-stub.md": STUB})
        self.install()

    def release(self, version, files):
        (self.plugin / ".claude-plugin").mkdir(exist_ok=True)
        (self.plugin / ".claude-plugin/plugin.json").write_text(json.dumps({"name": "azimuth", "version": version}))
        for rel, text in files.items():
            path = self.plugin / "templates" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.run_compare("--record", repo=False)

    def install(self):
        templates = self.plugin / "templates"
        shutil.copytree(templates / "azimuth", self.repo / ".skills/azimuth")
        for src, dst in (("githooks/pre-push", ".githooks/pre-push"), ("github/ISSUE_TEMPLATE/bug.md", ".github/ISSUE_TEMPLATE/bug.md"),
                         ("github/pull_request_template.md", ".github/pull_request_template.md")):
            (self.repo / dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(templates / src, self.repo / dst)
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
        self.release("0.2.0", {
            "azimuth/azimuth.toml": '[rules]\ntests = []\n\n[labels]\nready-for-human = "needs-human"\nblocked = "blocked"\n',
            "azimuth/RULES.md": RULES.format(d4="Ask only for what only the human can give.", more="| L5 | Rows name checks. | Why. | Hook / CI |\n"),
            "azimuth/tools/a.py": "v2\n", "azimuth/tools/b.py": "v2\n", "azimuth/tools/c.py": "new\n"})

    def test_a_fresh_install_is_the_same_as_its_templates(self):
        result, states = self.states()
        self.assertEqual(states[".skills/azimuth/tools/a.py"], "same")
        self.assertEqual(states["CLAUDE.md (the block between its markers)"], "same")
        self.assertEqual(states[".skills/azimuth/tickets/ideas.md"], "data")
        self.assertEqual(states[".skills/azimuth/RULES.md"], "yours")
        self.assertEqual({s for s in states.values()}, {"same", "data", "yours"})
        self.assertIsNone(result["installed"])

    def test_files_split_into_update_changed_new_and_yours(self):
        (self.repo / ".skills/azimuth/tools/b.py").write_text("mine\n")
        (self.repo / ".githooks/pre-push").write_text("hook\nmy line\n")
        self.second_release()
        result, states = self.states()
        self.assertEqual(states[".skills/azimuth/tools/a.py"], "update")   # untouched, the template moved
        self.assertEqual(states[".skills/azimuth/tools/b.py"], "changed")  # both moved: a diff to read
        self.assertEqual(states[".skills/azimuth/tools/c.py"], "new")
        self.assertEqual(states[".githooks/pre-push"], "yours")             # only the user moved
        self.assertEqual(states[".github/pull_request_template.md"], "same")
        self.assertEqual(result["plugin"], "0.2.0")

    def test_a_rule_table_is_compared_row_by_row(self):
        rules = self.repo / ".skills/azimuth/RULES.md"
        rules.write_text(rules.read_text().replace("Test first.", "Test first, always.") + "| P1 | Ours. | Why. | Judgement |\n")
        self.second_release()
        result, _ = self.states()
        rows = {row["id"]: row["state"] for row in result["rows"][".skills/azimuth/RULES.md"]}
        self.assertEqual(rows, {"T1": "yours", "D4": "update", "L5": "new", "P1": "yours"})

    def test_a_new_row_whose_id_the_repository_used_is_not_hidden(self):
        rules = self.repo / ".skills/azimuth/RULES.md"
        rules.write_text(rules.read_text() + "| L5 | Ours, under the same ID. | Why. | Judgement |\n")
        self.second_release()
        result, _ = self.states()
        self.assertEqual({row["id"]: row["state"] for row in result["rows"][".skills/azimuth/RULES.md"]}["L5"], "taken")

    def test_an_id_the_repository_used_is_taken_even_when_the_template_row_changed_since(self):
        rules = self.repo / ".skills/azimuth/RULES.md"
        rules.write_text(rules.read_text() + "| L5 | Ours, under the same ID. | Why. | Judgement |\n")
        self.second_release()
        self.release("0.3.0", {"azimuth/RULES.md": RULES.format(d4="Ask only for what only the human can give.",
                                                                more="| L5 | Rows name checks, and tests exist. | Why. | Hook / CI |\n")})
        result, _ = self.states()
        self.assertEqual({row["id"]: row["state"] for row in result["rows"][".skills/azimuth/RULES.md"]}["L5"], "taken")

    def test_what_the_repository_declined_is_not_offered_again(self):
        self.second_release()
        marker = self.repo / ".skills/azimuth/azimuth.toml"
        marker.write_text(marker.read_text() + '\n[update]\ndeclined = [".skills/azimuth/tools/c.py", "L5"]\n')
        result, states = self.states()
        self.assertEqual(states[".skills/azimuth/tools/c.py"], "declined")
        self.assertEqual({row["id"]: row["state"] for row in result["rows"][".skills/azimuth/RULES.md"]}["L5"], "declined")
        self.assertNotIn("L5", self.run_compare().stdout.split("rows of")[-1])

    def test_a_number_used_before_and_after_the_restart_counts_from_the_earlier_one(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import compare
        finally:
            sys.path.pop(0)
        lock = {"0.0.0-0.1.0": "a", "0.0.0-0.2.0": "b", "0.1.0": "c", "0.1.1": "d"}
        self.assertEqual(compare.since(lock, "0.1.1"), (["a", "b", "c"], ["d"]))
        self.assertEqual(compare.since(lock, "0.2.0"), (["a"], ["b", "c", "d"]))
        self.assertEqual(compare.since(lock, "0.1.0"), ([], ["a", "b", "c", "d"]))
        self.assertEqual(compare.since(lock, None), ([], ["a", "b", "c", "d"]))

    def test_a_row_changed_on_both_sides_is_changed(self):
        rules = self.repo / ".skills/azimuth/RULES.md"
        rules.write_text(rules.read_text().replace("Stop and ask.", "Ask the owner."))
        self.second_release()
        result, _ = self.states()
        self.assertIn({"id": "D4", "state": "changed"}, result["rows"][".skills/azimuth/RULES.md"])

    def test_keys_the_template_gained_are_listed(self):
        self.second_release()
        result, _ = self.states()
        self.assertEqual(result["keys"][".skills/azimuth/azimuth.toml"], ["rules.tests", "labels.blocked"])

    def test_a_declined_key_is_not_listed_as_missing(self):
        self.second_release()
        marker = self.repo / ".skills/azimuth/azimuth.toml"
        marker.write_text(marker.read_text() + '\n[update]\ndeclined = ["rules.tests"]\n')
        self.assertEqual(self.states()[0]["keys"][".skills/azimuth/azimuth.toml"], ["labels.blocked"])

    def test_apply_replaces_a_file_and_refuses_the_repository_s_own(self):
        self.second_release()
        self.assertEqual(self.run_compare("--apply", ".skills/azimuth/tools/a.py", "azimuth/tools/c.py").returncode, 0)
        self.assertEqual((self.repo / ".skills/azimuth/tools/a.py").read_text(), "v2\n")
        self.assertEqual((self.repo / ".skills/azimuth/tools/c.py").read_text(), "new\n")
        refused = self.run_compare("--apply", ".skills/azimuth/RULES.md")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("Stop and ask.", (self.repo / ".skills/azimuth/RULES.md").read_text())

    def test_diff_shows_the_installed_file_against_its_template(self):
        (self.repo / ".skills/azimuth/tools/b.py").write_text("mine\n")
        self.second_release()
        out = self.run_compare("--diff", ".skills/azimuth/tools/b.py").stdout
        self.assertIn("-mine", out)
        self.assertIn("+v2", out)

    def test_stamp_records_the_version_and_narrows_the_comparison(self):
        (self.repo / ".githooks/pre-push").write_text("my own hook\n")
        self.second_release()
        self.assertEqual(self.run_compare("--stamp").returncode, 0)
        marker = (self.repo / ".skills/azimuth/azimuth.toml").read_text()
        self.assertTrue(marker.startswith('version = "0.2.0"'), marker)
        result, states = self.states()
        self.assertEqual(result["installed"], "0.2.0")
        self.assertEqual(states[".githooks/pre-push"], "yours")
        self.release("0.3.0", {"githooks/pre-push": "hook v3\n"})
        self.run_compare("--stamp")
        self.assertEqual((self.repo / ".skills/azimuth/azimuth.toml").read_text().count("version ="), 1)

    def test_after_stamp_a_file_left_old_is_behind_and_never_yours(self):
        self.second_release()
        self.run_compare("--stamp")  # nothing applied
        result, states = self.states()
        self.assertEqual(states[".skills/azimuth/tools/a.py"], "behind")
        self.assertEqual({row["id"]: row["state"] for row in result["rows"][".skills/azimuth/RULES.md"]}["D4"], "behind")
        self.release("0.3.0", {"azimuth/tools/a.py": "v3\n"})
        self.assertEqual(self.states()[1][".skills/azimuth/tools/a.py"], "update")

    def test_a_repository_without_the_plugin_is_refused(self):
        shutil.rmtree(self.repo / ".skills")
        self.assertNotEqual(self.run_compare().returncode, 0)

    def as_meridian(self):
        """The repository as the plugin left it when it was named meridian."""
        old = self.repo / ".skills/meridian"
        (self.repo / ".skills/azimuth").rename(old)
        (old / "azimuth.toml").rename(old / "meridian.toml")
        (old / "meridian.toml").write_text('[checks]\nfast = ["python3 .skills/meridian/tools/a.py"]\n')
        (self.repo / "CLAUDE.md").write_text("# Project\n\n" + STUB.replace("azimuth", "meridian") + "\nRun /meridian:init. See meridian.toml.\n")
        (self.repo / "ci.yml").write_text("run: python3 .skills/meridian/tools/check.py --full\n")
        for command in (["init", "-q"], ["add", "-A"]):
            subprocess.run(["git", *command], cwd=self.repo, check=True)

    def test_rename_moves_a_repository_set_up_as_meridian(self):
        self.as_meridian()
        refused = self.run_compare()
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("--rename", refused.stderr)
        out = self.run_compare("--rename")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertFalse((self.repo / ".skills/meridian").exists())
        self.assertIn(".skills/azimuth/tools/a.py", (self.repo / ".skills/azimuth/azimuth.toml").read_text())
        self.assertEqual((self.repo / "ci.yml").read_text(), "run: python3 .skills/azimuth/tools/check.py --full\n")
        self.assertNotIn("meridian", (self.repo / "CLAUDE.md").read_text())
        _, states = self.states()
        self.assertEqual(states["CLAUDE.md (the block between its markers)"], "same")
        self.assertEqual(states[".skills/azimuth/tools/a.py"], "same")

    def test_rename_replaces_an_untouched_template_so_the_tools_work_at_once(self):
        (self.repo / ".githooks/pre-push").write_text("python3 .skills/meridian/tools/check.py\n")
        self.release("0.1.0", {"githooks/pre-push": "python3 .skills/meridian/tools/check.py\n"})
        self.release("0.3.0", {"githooks/pre-push": "python3 .skills/azimuth/tools/check.py\n"})
        self.as_meridian()
        self.assertEqual(self.run_compare("--rename").returncode, 0)
        self.assertEqual((self.repo / ".githooks/pre-push").read_text(), "python3 .skills/azimuth/tools/check.py\n")
        _, states = self.states()
        self.assertEqual(states[".githooks/pre-push"], "same")

    def test_rename_leaves_another_plugin_s_files_alone_and_lists_what_still_has_the_old_name(self):
        agent = self.repo / ".skills/pulsar/agents/reviewer.md"
        agent.parent.mkdir(parents=True)
        agent.write_text("Read .skills/meridian/RULES.md first.\n")
        (self.repo / "notes.md").write_text("We use meridian for tickets.\n")
        self.as_meridian()
        out = self.run_compare("--rename")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(agent.read_text(), "Read .skills/meridian/RULES.md first.\n")
        self.assertIn(".skills/pulsar/agents/reviewer.md:1: Read .skills/meridian/RULES.md first.", out.stdout)
        self.assertIn("notes.md:1: We use meridian for tickets.", out.stdout)

    def test_rename_refuses_when_there_is_nothing_to_move(self):
        self.assertNotEqual(self.run_compare("--rename").returncode, 0)
        self.assertTrue((self.repo / ".skills/azimuth/azimuth.toml").exists())

    def test_the_lock_holds_the_templates_of_the_current_version(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import compare
        finally:
            sys.path.pop(0)
        self.assertEqual(compare.load_lock().get(compare.plugin_version()), compare.snapshot(),
                         "templates changed: run `python3 scripts/compare.py --record` (and bump the version when it is released)")


if __name__ == "__main__":
    unittest.main()
