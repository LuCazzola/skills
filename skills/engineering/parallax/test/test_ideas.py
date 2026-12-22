"""The MkDocs hook that fills the Ideas page from azimuth's table."""
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "templates/docs/parallax/tools"))
import ideas  # noqa: E402

TABLE = """# Ideas

Some text with a | bar.

| ID | Noticed | Where | Issue |
|---|---|---|---|
| `ab12` | 2026-12-20 | `src/a.py`, `tools/b.py` | Let `run` take a seed \\| or two. |
| `cd34` | 2026-12-19 | `.github/x.yml` | Check <this>. |
"""


class Ideas(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        (self.repo / "docs/parallax").mkdir(parents=True)
        self.config = SimpleNamespace(config_file_path=str(self.repo / "docs/parallax/mkdocs.yml"))
        self.page = SimpleNamespace(file=SimpleNamespace(src_uri="ideas.md"), title="Ideas")

    def table(self, text=TABLE):
        path = self.repo / ideas.TABLE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_each_row_becomes_one_card_with_its_paths_and_folders(self):
        self.table()
        out = ideas.on_page_markdown(f"# Ideas\n\n{ideas.MARKER}\n", self.page, self.config, None)
        self.assertEqual(out.count('class="px-idea"'), 2)
        self.assertIn('id="idea-ab12" data-where="src tools"', out)
        self.assertIn("<code>src/a.py</code> <code>tools/b.py</code>", out)
        self.assertIn("take a seed | or two.", out)
        self.assertIn('data-where="github"', out)

    def test_the_menu_entry_carries_the_count(self):
        self.table()
        ideas.on_nav(SimpleNamespace(pages=[self.page]), self.config, None)
        self.assertEqual(self.page.title, "Ideas · 2")

    def test_without_azimuth_the_page_says_so(self):
        out = ideas.on_page_markdown(ideas.MARKER, self.page, self.config, None)
        self.assertIn("No ideas table", out)
        ideas.on_nav(SimpleNamespace(pages=[self.page]), self.config, None)
        self.assertEqual(self.page.title, "Ideas")

    def test_an_empty_table_says_no_idea_is_open(self):
        self.table("| ID | Noticed | Where | Issue |\n|---|---|---|---|\n")
        self.assertEqual(ideas.on_page_markdown(ideas.MARKER, self.page, self.config, None), "No idea is open.")

    def test_a_page_without_the_marker_is_left_alone(self):
        self.table()
        self.assertEqual(ideas.on_page_markdown("# Other\n", self.page, self.config, None), "# Other\n")


if __name__ == "__main__":
    unittest.main()
