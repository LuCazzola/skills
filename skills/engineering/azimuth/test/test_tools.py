"""Runs check.py and set_state.py on a throwaway repo, with a fake `gh` on PATH that logs its calls."""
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
  "issue view") if [ -e "$GH_VIEW.$3" ]; then cat "$GH_VIEW.$3"; else cat "$GH_VIEW"; fi ;;
  "issue list") cat "$GH_VIEW.list" 2>/dev/null ;;
  "repo view") : ;;
  "label list") printf '%s' "$GH_LABELS" ;;
esac
"""


class Tools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        self.azimuth = self.repo / ".skills/azimuth"
        shutil.copytree(TEMPLATES, self.azimuth, ignore=shutil.ignore_patterns("__pycache__"))
        bin_dir = Path(tmp.name) / "bin"
        bin_dir.mkdir()
        gh = bin_dir / "gh"
        gh.write_text(FAKE_GH)
        gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
        self.log = Path(tmp.name) / "gh.log"
        self.view = Path(tmp.name) / "view.json"
        self.env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "GH_LOG": str(self.log),
                    "GH_VIEW": str(self.view)}

    def configure(self, text):
        (self.azimuth / "azimuth.toml").write_text(text)

    def run_tool(self, name, *args):
        return subprocess.run([sys.executable, str(self.azimuth / "tools" / name), *args],
                              cwd=self.repo, env=self.env, capture_output=True, text=True)

    def calls(self):
        return self.log.read_text() if self.log.exists() else ""

    def test_fast_runs_only_fast_checks_from_the_repo_root(self):
        self.configure('[checks]\nfast = ["touch fast.ran"]\nfull = ["touch full.ran"]\n')
        self.assertEqual(self.run_tool("check.py").returncode, 0)
        self.assertTrue((self.repo / "fast.ran").exists())
        self.assertFalse((self.repo / "full.ran").exists())

    def test_full_runs_fast_then_full(self):
        self.configure('[checks]\nfast = ["touch fast.ran"]\nfull = ["test -e fast.ran && touch full.ran"]\n')
        self.assertEqual(self.run_tool("check.py", "--full").returncode, 0)
        self.assertTrue((self.repo / "full.ran").exists())

    def test_a_failing_check_fails_the_run_and_later_checks_still_run(self):
        self.configure('[checks]\nfast = ["false", "touch later.ran"]\n')
        out = self.run_tool("check.py")
        self.assertEqual(out.returncode, 1)
        self.assertTrue((self.repo / "later.ran").exists())
        self.assertIn("FAIL false", out.stderr)

    def test_no_checks_configured_passes_and_says_so(self):
        self.configure("")
        out = self.run_tool("check.py")
        self.assertEqual(out.returncode, 0)
        self.assertIn("no checks configured", out.stderr)

    def track(self, files):
        for name, text in files.items():
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        subprocess.run("git init -q && git add -A", shell=True, cwd=self.repo, check=True)

    def test_large_tests_are_a_warning_that_fails_nothing(self):
        self.track({"src/a.py": "x = 1\n\n" * 10, "tests/test_a.py": "x\n" * 1, "tests/test_b.py": "x\n" * 2,
                    "tests/test_c.py": "x\n" * 3, "tests/test_d.py": "x\n" * 4})
        for config, warns in (("", True), ("max_test_ratio = 0.9", True), ("max_test_ratio = 1", False), ("max_test_ratio = 0", False)):
            self.configure(f'[checks]\nfast = ["true"]\n{config}\n')
            out = self.run_tool("check.py")
            self.assertEqual((out.returncode, "warning" in out.stderr), (0, warns), config)
            if warns:
                self.assertIn("1.00 times", out.stderr)
                self.assertIn("tests/test_d.py (4), tests/test_c.py (3), tests/test_b.py (2)\n", out.stderr)
        self.configure('[checks]\nfast = ["true"]\nmax_test_ratio = "half"\n')
        self.assertEqual(self.run_tool("check.py").returncode, 0)
        self.assertEqual(list(self.azimuth.rglob("__pycache__")), [])

    def test_the_count_knows_common_layouts_and_leaves_out_what_nobody_wrote_by_hand(self):
        tests = ["pkg/store_test.go", "web/cart.spec.ts", "web/__tests__/cart.js", "app/src/test/java/Shop.java",
                 "Shop.Tests/Cart.cs", "ShopTests/Cart.swift", "spec/cart_spec.rb", "src/CartTest.php", "tests/helper.py"]
        code = ["pkg/store.go", "src/latest.py", "src/PodSpec.java", "src/contest/a.ts", "templates/docs/tool.py"]
        neither = ["docs/site.js", "vendor/lib.go", "web/app.min.js", "api/a_pb2.py", "tests/fixtures/a.py", "tests/data.json",
                   ".tools/a.py", "README.md", "sdk/client.py"]
        self.track({**{name: "x\n" for name in tests + code + neither}, ".gitattributes": "sdk/** linguist-generated\n",
                    "src/made.go": "// Code generated by a tool. DO NOT EDIT.\n",
                    "src/lib.rs": "fn a() {}\n\n#[cfg(test)]\nmod tests {\n}\n"})
        out = self.run_tool("count_tests.py")
        self.assertIn(f"code: {len(code) + 1} lines, tests: {len(tests) + 3} lines in {len(tests) + 1} files", out.stdout, out.stderr)

    def write_rules(self, *enforced):
        rows = "".join(f"| T{i} | A rule. | A reason. | {cell} |\n" for i, cell in enumerate(enforced, 1))
        (self.azimuth / "RULES.md").write_text("| ID | Rule | Why | Enforced by |\n|---|---|---|---|\n" + rows)

    def test_the_shipped_rule_table_passes_its_own_check(self):
        out = self.run_tool("check_rules.py")
        self.assertEqual((out.returncode, out.stdout.strip()), (0, "rules check passed"), out.stderr)

    def test_a_rule_that_names_no_check_fails(self):
        self.configure("")
        self.write_rules("Judgement: no check sees intent.", "", "somebody will look")
        out = self.run_tool("check_rules.py")
        self.assertEqual(out.returncode, 1)
        self.assertNotIn("T1:", out.stdout)
        self.assertIn("T2:", out.stdout)
        self.assertIn("T3:", out.stdout)

    def test_a_bare_test_or_lint_names_nothing(self):
        self.configure("")
        self.write_rules("Test", "Lint: `F401`", "Lint", "Hook / CI")
        out = self.run_tool("check_rules.py")
        self.assertEqual(out.returncode, 1)
        self.assertEqual([line.split(":")[0] for line in out.stdout.strip().splitlines()], ["T1", "T3"])

    def test_a_rule_that_cites_a_missing_test_fails(self):
        self.configure('[rules]\ntests = ["tests/*.py"]\n')
        (self.repo / "tests").mkdir()
        (self.repo / "tests/test_rules.py").write_text("def test_layers_stay_apart():\n    pass\n")
        self.write_rules("Test: `test_layers_stay_apart`", "Test: `test_gone`")
        out = self.run_tool("check_rules.py")
        self.assertEqual(out.returncode, 1)
        self.assertEqual(out.stdout.strip(), "T2: cites the test `test_gone`, which does not exist")

    def test_a_rule_test_that_no_rule_cites_fails(self):
        self.configure('[rules]\ntests = ["tests/*.py"]\nrule_tests = ["tests/test_rules.py"]\n')
        (self.repo / "tests").mkdir()
        (self.repo / "tests/test_rules.py").write_text("def test_cited():\n    pass\n\ndef test_orphan():\n    pass\n")
        self.write_rules("Test: `test_cited`")
        out = self.run_tool("check_rules.py")
        self.assertEqual(out.returncode, 1)
        self.assertIn("tests/test_rules.py: `test_orphan` is a rule test that no row of RULES.md cites", out.stdout)
        self.assertNotIn("test_cited", out.stdout)

    def test_set_state_adds_the_label_and_removes_other_states_only(self):
        self.configure("")
        self.view.write_text(json.dumps({"labels": [{"name": "ready-for-agent"}, {"name": "Prio:WANTED"}]}))
        out = self.run_tool("set_state.py", "#7", "in-progress")
        self.assertEqual(out.stdout.strip(), "#7 in-progress", out.stderr)
        self.assertIn("issue edit 7 --add-label in-progress --remove-label ready-for-agent", self.calls())
        self.assertNotIn("Prio:WANTED", self.calls().split("issue edit")[1])

    def test_set_state_removes_a_stray_default_name_beside_the_mapped_one(self):
        self.configure('[labels]\nready-for-human = "needs-owner"\n')
        self.view.write_text(json.dumps({"labels": [{"name": "ready-for-human"}, {"name": "needs-owner"},
                                                    {"name": "needs-human"}, {"name": "Prio:HIGH"}]}))
        self.run_tool("set_state.py", "7", "ready-for-agent")
        edit = self.calls().split("issue edit")[1]
        for stray in ("ready-for-human", "needs-owner", "needs-human"):
            self.assertIn(f"--remove-label {stray}", edit)
        self.assertNotIn("Prio:HIGH", edit)

    def test_stray_lists_state_labels_under_a_name_the_repository_does_not_use(self):
        self.configure('[labels]\nready-for-human = "needs-owner"\n')
        out = subprocess.run([sys.executable, str(self.azimuth / "tools/set_state.py"), "--stray"], cwd=self.repo,
                             env={**self.env, "GH_LABELS": "bug\nneeds-owner\nready-for-human\nin-review\n"},
                             capture_output=True, text=True)
        self.assertEqual(out.stdout.split(), ["ready-for-human"], out.stderr)

    def view_n(self, number, **fields):
        Path(f"{self.view}.{number}").write_text(json.dumps(fields))

    def test_blocked_names_its_blocker_and_the_state_it_had(self):
        self.configure("")
        self.view.write_text(json.dumps({"labels": [{"name": "in-progress"}]}))
        out = self.run_tool("set_state.py", "7", "blocked", "--blocked-by", "#3", "9")
        self.assertEqual(out.stdout.strip(), "#7 blocked", out.stderr)
        self.assertIn("issue edit 7 --add-label blocked --remove-label in-progress", self.calls())
        self.assertIn("issue comment 7 --body Blocked by #3, #9. Was: in-progress.", self.calls())

    def test_blocked_needs_a_blocker_and_only_blocked_takes_one(self):
        self.configure("")
        self.view.write_text(json.dumps({"labels": []}))
        self.assertNotEqual(self.run_tool("set_state.py", "7", "blocked").returncode, 0)
        self.assertNotEqual(self.run_tool("set_state.py", "7", "in-review", "--blocked-by", "3").returncode, 0)
        self.assertNotIn("issue edit", self.calls())

    def test_unblock_releases_only_issues_whose_blockers_are_all_closed(self):
        self.configure("")
        Path(f"{self.view}.list").write_text(json.dumps([{"number": 7}, {"number": 8}, {"number": 9}]))
        note = lambda text: [{"body": "**builder**\n\nearlier"}, {"body": text}]
        self.view_n(7, labels=[{"name": "blocked"}], comments=note("Blocked by #3. Was: in-progress."))
        self.view_n(8, labels=[{"name": "blocked"}], comments=note("Blocked by #3, #4. Was: ready-for-agent."))
        self.view_n(9, labels=[{"name": "blocked"}], comments=note("Blocked by #3."))
        self.view_n(3, state="CLOSED")
        self.view_n(4, state="OPEN")
        out = self.run_tool("set_state.py", "--unblock")
        self.assertEqual(out.stdout.splitlines(), ["#7 ready-for-agent", "#9 needs-triage"], out.stderr)
        self.assertIn("issue edit 7 --add-label ready-for-agent --remove-label blocked", self.calls())
        self.assertIn("issue comment 7 --body Unblocked: #3 closed.", self.calls())
        self.assertNotIn("issue edit 8", self.calls())

    def test_set_state_uses_the_repository_label_mapping(self):
        self.configure('[labels]\nready-for-agent = "afk"\nin-review = "reviewing"\n')
        self.view.write_text(json.dumps({"labels": [{"name": "afk"}]}))
        self.run_tool("set_state.py", "7", "in-review")
        self.assertIn("--add-label reviewing --remove-label afk", self.calls())

    def test_ready_for_human_is_labelled_needs_human_by_default(self):
        self.configure("")
        self.view.write_text(json.dumps({"labels": []}))
        self.run_tool("set_state.py", "7", "ready-for-human", "--comment", "which port?")
        self.assertIn("issue edit 7 --add-label needs-human", self.calls())

    def test_the_template_maps_ready_for_human_to_needs_human(self):
        self.view.write_text(json.dumps({"labels": []}))
        self.run_tool("set_state.py", "7", "ready-for-human", "--comment", "which port?")
        self.assertIn("issue edit 7 --add-label needs-human", self.calls())

    def test_handing_to_a_human_needs_the_question(self):
        self.configure("")
        self.view.write_text(json.dumps({"labels": []}))
        self.assertNotEqual(self.run_tool("set_state.py", "7", "ready-for-human").returncode, 0)
        self.assertEqual(self.calls(), "")
        self.assertEqual(self.run_tool("set_state.py", "7", "ready-for-human", "--comment", "which port?").returncode, 0)
        self.assertIn("issue comment 7 --body which port?", self.calls())


if __name__ == "__main__":
    unittest.main()
