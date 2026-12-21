"""The declarative blocks of the User Guide: the YAML subset, the shape of each kind, the story
check, and that parallax.js reads the same text the same way (needs node; skipped without it)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "templates/docs/parallax"
sys.path.insert(0, str(TEMPLATE / "tools"))
import blocks  # noqa: E402

FLOW = """kind: flow
title: How a file is read
direction: down
variants: [small, large]
steps:
  - id: read
    label: Read
    text: "The loader reads the file: header first."
    code: src/pkg/core.py
  - id: index
    label: Build the index
    only: [large]
"""
SAMPLES = {
    "flow": FLOW,
    "states": "kind: states\nstates:\n  - id: queued\n    label: Queued\n  - id: running\n    label: Running\n"
              "transitions:\n  - from: queued\n    to: running\n    label: a worker takes it\n",
    "plot": "kind: plot\nx:\n  label: attempt\n  min: 0\n  max: 6\ny:\n  label: wait (s)\n  min: 0\n  max: 64\n"
            "param:\n  name: base\n  min: 1\n  max: 3\n  step: 0.5\n  value: 2\nexpr: min(60, base ** x)\ncode: src/pkg/core.py\n",
    "tabs": "kind: tabs\ntabs:\n  - label: CLI\n    lang: bash\n    text: |\n      app run --fast\n\n      app stop\n"
            "  - label: Python\n    text: run(fast=True)\n",
    "compare": "kind: compare\nbefore:\n  label: Before\n  text: 12 s\nafter:\n  label: After\n  text: 3 s\n",
}


class Subset(unittest.TestCase):
    def test_nested_lists_mappings_and_scalars(self):
        data = blocks.parse(FLOW)
        self.assertEqual(data["variants"], ["small", "large"])
        self.assertEqual(data["steps"][0], {"id": "read", "label": "Read", "text": "The loader reads the file: header first.",
                                            "code": "src/pkg/core.py"})
        self.assertEqual(data["steps"][1]["only"], ["large"])

    def test_a_text_block_keeps_its_lines(self):
        self.assertEqual(blocks.parse(SAMPLES["tabs"])["tabs"][0]["text"], "app run --fast\n\napp stop")

    def test_numbers_and_booleans(self):
        self.assertEqual(blocks.parse("a: 1\nb: -2.5\nc: true\nd: '3'\n# note\n\ne:\n"), {"a": 1, "b": -2.5, "c": True, "d": "3", "e": None})

    def test_errors_name_the_line(self):
        for text, needle in (("kind: flow\n   steps: 1\n", "line 2"), ("kind: flow\nkind: plot\n", "given twice"),
                             ("kind flow\n", "line 1"), ("", "empty")):
            with self.assertRaises(blocks.BlockError) as caught:
                blocks.parse(text)
            self.assertIn(needle, str(caught.exception))

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_the_browser_script_reads_the_subset_the_same_way(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        script = Path(tmp.name) / "parallax.mjs"  # node reads a bare .js file as CommonJS
        shutil.copy(TEMPLATE / "pages/javascripts/parallax.js", script)
        program = ("import('" + script.as_uri() + "').then(m => { let d = ''; process.stdin.on('data', c => d += c)"
                   ".on('end', () => console.log(JSON.stringify(m.parse(d)))); });")
        for name, text in SAMPLES.items():
            out = subprocess.run(["node", "-e", program], input=text, capture_output=True, text=True)
            self.assertEqual(json.loads(out.stdout or "null"), blocks.parse(text), f"{name}: {out.stderr}")


class Shapes(unittest.TestCase):
    def check(self, text, existing=("src/pkg/core.py", "scripts/render.py", "assets/a.svg", "assets/clip.mp4"), stale=False):
        return blocks.check(text, lambda p: p in existing, lambda p: p if p in existing else None, lambda s, m: stale)

    def test_every_sample_is_sound(self):
        for name, text in SAMPLES.items():
            self.assertEqual(self.check(text)[0], [], name)

    def test_a_flow_gives_the_ids_of_its_steps(self):
        self.assertEqual(self.check(FLOW)[1], ["read", "index"])

    def test_a_cited_path_must_exist(self):
        self.assertEqual(self.check(FLOW, existing=())[0], ["step `read`: missing path src/pkg/core.py"])

    def test_an_unknown_kind_or_key_is_refused(self):
        self.assertIn("`kind` must be one of", self.check("kind: chart\n")[0][0])
        self.assertIn("unknown key `colour`", " ".join(self.check(FLOW + "colour: red\n")[0]))

    def test_ids_are_unique_and_variants_are_declared(self):
        twice = FLOW.replace("id: index", "id: read").replace("only: [large]", "only: [huge]")
        problems = " ".join(self.check(twice)[0])
        self.assertIn("used twice", problems)
        self.assertIn("`huge`, which is not in `variants`", problems)

    def test_a_transition_names_states(self):
        self.assertIn("`to` names `done`", " ".join(self.check(SAMPLES["states"].replace("to: running", "to: done"))[0]))

    def test_a_plot_expression_uses_only_known_names(self):
        problems = self.check(SAMPLES["plot"].replace("base ** x", "base ** x + os.system(1)"))[0]
        self.assertTrue(any("`expr`" in p for p in problems), problems)

    def test_a_picture_or_clip_names_the_script_that_makes_it(self):
        media = "kind: media\nsrc: assets/clip.mp4\ncaption: The walk after the change.\n"
        self.assertIn("`script`", " ".join(self.check(media)[0]))
        self.assertEqual(self.check(media + "script: scripts/render.py\ninputs: [src/pkg/core.py]\n")[0], [])
        self.assertIn("missing path assets/gone.mp4", " ".join(self.check(media.replace("clip", "gone") + "script: scripts/render.py\n")[0]))
        compare = SAMPLES["compare"].replace("text: 12 s", "image: assets/a.svg")
        self.assertIn("`script`", " ".join(self.check(compare)[0]))

    def test_a_stale_clip_is_named(self):
        media = "kind: media\nsrc: assets/clip.mp4\ncaption: The walk.\nscript: scripts/render.py\n"
        self.assertEqual(self.check(media, stale=True)[0], ["media: assets/clip.mp4 is older than what makes it; run scripts/render.py again"])


class InPages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        shutil.copytree(TEMPLATE / "tools", self.repo / "docs/parallax/tools", ignore=shutil.ignore_patterns("__pycache__"))
        self.write("docs/parallax/parallax.toml", 'source_roots = ["src"]\n')
        self.write("docs/parallax/mkdocs.yml", "nav: []\n")
        self.write("src/pkg/core.py", "x = 1\n")

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def page(self, body):
        self.write("docs/parallax/pages/user-guide/loader.md", "# Loader\n\nCode: `src/pkg/core.py`\n\n" + body)
        return subprocess.run([sys.executable, "docs/parallax/tools/check_docs.py"], cwd=self.repo, capture_output=True, text=True)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.repo, check=True, capture_output=True)

    def story(self, second="index"):
        return ('<div class="parallax-story" data-label="Step by step" markdown>\n<div class="parallax-figure" markdown>\n\n'
                f"```parallax\n{FLOW}```\n\n</div>\n<div class=\"parallax-steps\" markdown>\n\n"
                f"## 1) Read {{#read}}\n\nIt reads.\n\n## 2) Index {{#{second}}}\n\nIt indexes.\n\n</div>\n</div>\n")

    def test_a_sound_block_passes_the_docs_check(self):
        out = self.page(f"```parallax\n{FLOW}```\n")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_a_broken_block_fails_with_its_line(self):
        out = self.page(f"Intro.\n\n```parallax\n{FLOW.replace('src/pkg/core.py', 'src/pkg/gone.py')}```\n")
        self.assertEqual(out.returncode, 1)
        self.assertIn("user-guide/loader.md:7: step `read`: missing path src/pkg/gone.py", out.stdout)

    def test_a_story_whose_sections_name_the_figure_s_parts_passes(self):
        out = self.page(self.story())
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_a_story_section_must_name_a_part_of_the_figure(self):
        out = self.page(self.story(second="sort"))
        self.assertEqual(out.returncode, 1)
        self.assertIn("the section `sort` names no part of the figure (read, index)", out.stdout)

    def test_a_story_div_needs_the_markdown_attribute(self):
        out = self.page(self.story().replace('data-label="Step by step" markdown>', 'data-label="Step by step">'))
        self.assertIn("needs the `markdown` attribute", out.stdout)

    def test_a_clip_older_than_its_script_is_stale(self):
        media = "```parallax\nkind: media\nsrc: user-guide/clip.mp4\ncaption: The walk.\nscript: scripts/render.py\n```\n"
        self.write("docs/parallax/pages/user-guide/clip.mp4", "v1")
        self.write("scripts/render.py", "v1\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "one", "--date", "2026-01-01T00:00:00")
        self.assertEqual(self.page(media).returncode, 0)
        self.write("scripts/render.py", "v2\n")
        self.git("add", "-A")
        env_commit = ["commit", "-q", "-m", "two"]
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *env_commit], cwd=self.repo, check=True, capture_output=True,
                       env={"GIT_COMMITTER_DATE": "2030-01-01T00:00:00", "PATH": "/usr/bin:/bin"})
        out = self.page(media)
        self.assertIn("clip.mp4 is older than what makes it; run scripts/render.py again", out.stdout)


if __name__ == "__main__":
    unittest.main()
