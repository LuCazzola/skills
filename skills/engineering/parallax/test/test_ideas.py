"""tools/ideas.py: writes the Ideas page from azimuth's table."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "templates/docs/parallax/tools"))
import ideas  # noqa: E402

TABLE = r"""# Ideas

Some text with a | bar.

| ID | Noticed | Where | Issue |
|---|---|---|---|
| `ab12` | 2026-12-20 | `src/a.py`, `tools/b.py` | Let `run` take a seed \| or two. |
| `cd34` | 2026-12-19 | `.github/x.yml` | Check <this>. |
"""


class Ideas(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.parallax = self.repo / "docs/parallax"
        (self.parallax / "pages").mkdir(parents=True)

    def table(self, text=TABLE):
        path = self.repo / ideas.TABLE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def page(self):
        return (self.parallax / ideas.PAGE).read_text()

    def test_each_row_becomes_one_card_with_its_paths_and_folders(self):
        self.table()
        self.assertEqual(ideas.write_page(self.parallax), 2)
        page = self.page()
        self.assertTrue(page.startswith(ideas.GENERATED))
        self.assertIn('# Ideas { data-kicker="Ideas" data-box="lead-2" }', page)
        self.assertIn("Source: `.skills/azimuth/tickets/ideas.md` · newest first\n{ .px-codeline }", page)
        self.assertEqual(page.count("```parallax"), 1)
        data = self.block(page)
        self.assertEqual((data["kind"], data["layout"], data["filter"], data["clamp"]), ("cards", "stack", "folder", ideas.CLAMP))
        first, second = data["cards"]
        self.assertEqual((first["id"], first["badge"], first["meta"], first["tone"]), ("idea-ab12", "ab12", "noticed 2026-12-20", "lead-2"))
        self.assertEqual(first["tags"], ["src/a.py", "tools/b.py"])
        self.assertEqual(first["text"], "Let `run` take a seed | or two.")
        self.assertEqual(second["tags"], [".github/x.yml"])
        self.assertEqual(second["text"], "Check <this>.")

    def block(self, page):
        """The page's one block, read by the same reader as the docs check; it must pass it."""
        import blocks
        source = page.split("```parallax\n", 1)[1].split("```", 1)[0]
        self.assertEqual(blocks.check(source, lambda p: True, lambda p: None, lambda *a: False)[0], [])
        return blocks.parse(source)

    def test_values_that_would_read_as_other_yaml_are_quoted(self):
        self.table(TABLE.replace("`ab12`", "`1234`").replace("`src/a.py`", "`#odd: path`"))
        ideas.write_page(self.parallax)
        first = self.block(self.page())["cards"][0]
        self.assertEqual((first["badge"], first["id"], first["tags"][0]), ("1234", "idea-1234", "#odd: path"))

    def test_without_azimuth_nothing_is_written(self):
        self.assertIsNone(ideas.write_page(self.parallax))
        self.assertFalse((self.parallax / ideas.PAGE).exists())

    def test_an_empty_table_says_no_idea_is_open(self):
        self.table("| ID | Noticed | Where | Issue |\n|---|---|---|---|\n")
        self.assertEqual(ideas.write_page(self.parallax), 0)
        self.assertIn("No idea is open.", self.page())

    def test_an_unchanged_page_is_not_rewritten(self):
        self.table()
        ideas.write_page(self.parallax)
        page = self.parallax / ideas.PAGE
        before = page.stat().st_mtime_ns
        ideas.write_page(self.parallax)
        self.assertEqual(page.stat().st_mtime_ns, before)


if __name__ == "__main__":
    unittest.main()
