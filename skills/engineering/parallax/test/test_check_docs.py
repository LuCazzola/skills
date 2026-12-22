"""Runs the shipped docs check on throwaway repos."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "templates/docs/parallax/tools/check_docs.py"


class CheckDocs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.write("docs/parallax/parallax.toml", 'source_roots = ["src"]\n')
        self.write("docs/parallax/mkdocs.yml", "nav:\n  - Home: index.md\n")
        self.write("src/pkg/__init__.py", "")
        self.write("src/pkg/core.py", "x = 1\n")
        self.write("docs/parallax/pages/index.md", "# Home\n\nSee `src/pkg/core.py`.\n")
        dest = self.repo / "docs/parallax/tools/check_docs.py"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(SCRIPT, dest)
        shutil.copy(SCRIPT.with_name("blocks.py"), dest.with_name("blocks.py"))

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_check(self):
        return subprocess.run([sys.executable, "docs/parallax/tools/check_docs.py"], cwd=self.repo,
                              capture_output=True, text=True)

    def assert_clean(self):
        out = self.run_check()
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def assert_flags(self, *needles):
        out = self.run_check()
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        for needle in needles:
            self.assertIn(needle, out.stdout)

    def test_the_template_palette_passes(self):
        palette = SCRIPT.parents[1] / "pages/stylesheets/palette.css"
        self.write("docs/parallax/pages/stylesheets/palette.css", palette.read_text())
        self.assert_clean()

    def test_a_lead_colour_too_light_for_text_fails(self):
        self.write("docs/parallax/pages/stylesheets/palette.css",
                   ":root { --px-lead-1: #e2a620; --px-lead-1-deep: #0e3a6e; --px-ink: #101418; }\n")
        self.assert_flags("palette.css: light: --px-lead-1 on ground (links)")

    def test_the_dark_scheme_is_checked_on_the_dark_ground(self):
        self.write("docs/parallax/pages/stylesheets/palette.css",
                   ":root { --px-lead-1: #1d5fa6; }\n[data-md-color-scheme=\"slate\"] { --px-lead-1: #1d3557; }\n")
        self.assert_flags("palette.css: dark: --px-lead-1 on ground")

    def test_a_folder_git_ignores_is_not_a_path(self):
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.write(".gitignore", "build/\n")
        self.write("build/out.txt", "")
        self.write("docs/parallax/pages/index.md", "# Home\n\nSee `build/out`.\n")
        self.assert_clean()

    def test_clean_repo_passes(self):
        self.assert_clean()

    def test_missing_backticked_path_fails_with_location(self):
        self.write("docs/parallax/pages/index.md", "# Home\n\nline\nSee `src/pkg/gone.py`.\n")
        self.assert_flags("docs/parallax/pages/index.md:4", "src/pkg/gone.py")

    def test_root_level_file_with_extension_is_checked(self):
        self.write("real.toml", "")
        self.write("docs/parallax/pages/index.md", "`real.toml`\n")
        self.assert_clean()

    def test_paths_in_fenced_blocks_ignored(self):
        self.write("docs/parallax/pages/index.md", "```\n`src/pkg/gone.py`\n```\n")
        self.assert_clean()

    def test_non_paths_ignored(self):
        self.write("docs/parallax/pages/index.md",
                   "`<path>` `src/*.py` `https://x.y/z` `nowhere/b` `$HOME/x` `a b/c` `v1.2` `x.y`\n")
        self.assert_clean()

    def test_paths_outside_the_repo_ignored(self):
        self.write("docs/parallax/pages/index.md", "`/usr/bin/nope` `../other/nope.py` `~/nope.py`\n")
        self.assert_clean()

    def test_dotfile_at_root_is_checked(self):
        self.write("docs/parallax/pages/index.md", "`.github/workflows/gone.yml`\n")
        self.write(".github/workflows/real.yml", "")
        self.assert_flags("gone.yml")

    def test_only_pages_are_scanned(self):
        self.write("docs/parallax/notes/n.md", "`src/pkg/gone.py`\n")
        self.write("docs/other/old.md", "`src/pkg/gone.py`\n")
        self.assert_clean()

    def test_user_guide_page_needs_code_line(self):
        self.write("docs/parallax/pages/user-guide/part.md", "# Part\n\nProse.\n")
        self.assert_flags("docs/parallax/pages/user-guide/part.md", "Code:")

    def test_user_guide_index_is_exempt(self):
        self.write("docs/parallax/pages/user-guide/index.md", "# Why\n\nProse.\n" + self.SECTION)
        self.assert_clean()

    def test_code_line_accepted(self):
        self.write("docs/parallax/pages/user-guide/part.md", "# Part\n\nCode: `src/pkg/core.py`, `src/pkg`\n" + self.SECTION)
        self.assert_clean()

    def test_code_line_path_must_exist(self):
        self.write("docs/parallax/pages/user-guide/part.md", "# Part\n\nCode: `nowhere/gone.py`\n")
        self.assert_flags("docs/parallax/pages/user-guide/part.md:3", "nowhere/gone.py")

    def stubs(self):
        self.write("docs/parallax/pages/api/pkg/index.md", "::: pkg\n\n::: pkg.core\n")
        self.write("docs/parallax/mkdocs.yml", "nav:\n  - x: api/pkg/index.md\n")

    def test_no_api_dir_skips_stub_check(self):
        self.assert_clean()

    def test_complete_stubs_pass(self):
        self.stubs()
        self.assert_clean()

    def test_api_stub_missing_fails(self):
        self.stubs()
        self.write("src/pkg/sub/__init__.py", "")
        self.assert_flags("pkg.sub")

    def test_module_missing_from_stub_fails(self):
        self.stubs()
        self.write("src/pkg/extra.py", "")
        self.assert_flags("pkg.extra")

    def test_stale_api_stub_fails(self):
        self.stubs()
        self.write("docs/parallax/pages/api/old/index.md", "::: old\n")
        self.write("docs/parallax/mkdocs.yml", "nav:\n  - x: api/pkg/index.md\n  - y: api/old/index.md\n")
        self.assert_flags("old")

    def test_stub_not_in_nav_fails(self):
        self.stubs()
        self.write("docs/parallax/mkdocs.yml", "nav:\n  - Home: index.md\n")
        self.assert_flags("api/pkg/index.md", "nav")

    def test_renamed_top_folder_is_caught(self):
        self.write("docs/parallax/pages/index.md", "`src/pkg/core.py` and `lib_gone/pkg/core.py`\n")
        self.assert_flags("lib_gone/pkg/core.py")

    def test_missing_top_level_file_is_caught(self):
        self.write("docs/parallax/pages/index.md", "`missing_top.md`\n")
        self.assert_flags("missing_top.md")

    def test_bare_filename_found_elsewhere_passes(self):
        self.write("docs/parallax/pages/index.md", "`core.py`\n")
        self.assert_clean()

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.repo, check=True, capture_output=True)

    def test_a_bare_name_only_an_ignored_file_holds_fails_as_in_a_clean_clone(self):
        self.write(".gitignore", "data/\n")
        self.write("data/built/report.json", "{}")
        self.write("docs/parallax/pages/index.md", "# Home\n\nThe build writes `report.json`.\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")
        self.assert_flags("index.md:3", "report.json")

    def test_a_path_into_an_ignored_folder_fails_as_in_a_clean_clone(self):
        self.write(".gitignore", "data/\n")
        self.write("data/built/report.json", "{}")
        self.write("docs/parallax/pages/index.md", "# Home\n\nSee `data/built/report.json`.\n")
        self.git("init", "-q")
        self.assert_flags("index.md:3", "data/built/report.json")

    def test_a_new_file_not_yet_added_passes_in_git(self):
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")
        self.write("src/pkg/fresh.py", "x = 1\n")
        self.write("docs/parallax/pages/index.md", "# Home\n\nSee `src/pkg/fresh.py`, `fresh.py` and the folder `src/pkg`.\n")
        self.assert_clean()

    def test_a_bare_name_of_a_tracked_file_passes_in_git(self):
        self.write("docs/parallax/pages/index.md", "# Home\n\nSee `core.py`.\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")
        self.assert_clean()

    def test_docs_relative_path_passes(self):
        self.write("docs/parallax/pages/agent-guide/map.md", "x\n")
        self.write("docs/parallax/pages/index.md", "`agent-guide/map.md`\n")
        self.assert_clean()

    def test_code_line_without_backticks_is_checked(self):
        self.write("docs/parallax/pages/user-guide/part.md", "# Part\n\nCode: src/nothing_here.py\n")
        self.assert_flags("src/nothing_here.py")

    def test_nested_user_guide_page_needs_code_line(self):
        self.write("docs/parallax/pages/user-guide/sub/part.md", "# Part\n")
        self.assert_flags("docs/parallax/pages/user-guide/sub/part.md", "Code:")

    def test_flat_layout_skips_virtualenvs(self):
        self.stubs()
        self.write("docs/parallax/parallax.toml", 'source_roots = ["src", "."]\n')
        self.write(".venv/lib/site-packages/foo/__init__.py", "")
        self.write("venv/lib/site-packages/bar/__init__.py", "")
        out = self.run_check()
        self.assertNotIn("site-packages", out.stdout)

    LONG = ("The loader reads the file and then it checks the header and then it builds the index "
            "so that every later step can find a record without reading the whole file again.")

    def run_style(self):
        return subprocess.run([sys.executable, "docs/parallax/tools/check_docs.py", "--style"], cwd=self.repo,
                              capture_output=True, text=True)

    def style_page(self, text, toml='source_roots = ["src"]\nuser_guide_style = "ste100"\n'):
        self.write("docs/parallax/parallax.toml", toml)
        self.write("docs/parallax/pages/user-guide/loader.md", "# Loader\n\nCode: `src/pkg/core.py`\n\n" + text)

    def test_style_report_names_a_sentence_over_20_words(self):
        self.style_page(f"The loader reads one file. {self.LONG}\n")
        out = self.run_style()
        self.assertEqual(out.returncode, 1)
        self.assertIn("user-guide/loader.md:5: 32 words: The loader reads the file and then it", out.stdout)
        self.assertEqual(len(out.stdout.strip().splitlines()), 1)

    def test_style_report_passes_short_sentences_and_skips_what_is_not_prose(self):
        self.style_page("The loader reads one file. It keeps `a very long name that is code and counts as one word`.\n\n"
                        "| " + self.LONG + " |\n\n```text\n" + self.LONG + "\n```\n\n"
                        "- A list item is its own sentence.\n- So is this one, and each stays short enough to pass.\n")
        out = self.run_style()
        self.assertEqual((out.returncode, out.stdout.strip()), (0, "style report: no sentence over 20 words"))

    def test_style_report_skips_pending_pages(self):
        self.style_page(self.LONG + "\n", 'user_guide_style = "ste100"\nstyle_pending = ["user-guide/loader.md"]\n')
        self.assertEqual(self.run_style().returncode, 0)

    def test_style_report_says_when_no_page_claims_the_style(self):
        self.style_page(self.LONG + "\n", 'user_guide_style = "free"\n')
        self.assertIn("no page claims", self.run_style().stdout)

    def test_a_long_sentence_does_not_fail_the_docs_check(self):
        self.style_page(self.LONG + "\n" + self.SECTION)
        self.assert_clean()

    # ---- the page's own layout
    SECTION = '\n## The parts { data-kicker="1 · Parts" }\n\nProse.\n'

    def layout_page(self, body, rel="docs/parallax/pages/user-guide/part.md"):
        self.write(rel, "# Part\n\nCode: `src/pkg/core.py`\n" + self.SECTION + "\n" + body)

    def test_an_attribute_list_markdown_does_not_read_is_named(self):
        cases = {"The opening sentence. { .px-lead }\n": ":9: `{ .px-lead }` shows on the page as text",
                 "The opening sentence.\n\n{ .px-lead }\n": ":11:",
                 "One line.\n{ .px-lead }\nAnd more of the paragraph.\n": ":10:",
                 "![logo](a.png) { .px-logo }\n": ":9:",
                 "## Title { data-kicker=\"Why\" } more words\n": ":9:",
                 '<div class="px-wide" markdown>\n{ .px-lead }\n</div>\n': ":10:"}
        for body, where in cases.items():
            self.layout_page(body)
            self.assert_flags("user-guide/part.md" + where, "write it at the end of a title, or on its own line")

    def test_an_attribute_list_markdown_reads_passes(self):
        for body in ("The opening sentence.\n{ .px-lead }\n", "One line\nand two.\n{: .px-lead }\n\nNext.\n",
                     "![logo](a.png){ .px-logo }\n", "`code`{ .px-lead } and [a](#b){ .px-lead }\n",
                     "A set {a, b} and a {hole}.\n", "```text\nx { .px-lead }\n```\n", "| a { .px-lead } |\n|---|\n| b |\n",
                     '<div class="px-wide" markdown>\nText.\n{ .px-lead }\n</div>\n'):
            self.layout_page(body)
            self.assert_clean()

    def test_title_attributes_take_known_values(self):
        cases = {'## T { data-kicker="2 · X" data-figure="top" }\n': '`data-figure="top"` must be `left` or `right`',
                 '## T { data-kicker="2 · X" data-box="gold" }\n': '`data-box="gold"` must be `lead-1` or `lead-2` or `muted`',
                 '## T { data-kicker="" }\n': "`data-kicker` is empty",
                 '## T { data-kicker="2 · X" data-tone="lead-2" }\n': "`data-tone` on a title is now `data-box`",
                 '## T { data-kicker=Two words }\n': "`words` in the title's attributes is not an attribute",
                 '## T { data-kicker=“Two” }\n': "curly quotes"}
        for body, needle in cases.items():
            self.layout_page(body)
            self.assert_flags("user-guide/part.md:9", needle)
        self.layout_page('## T { #t data-kicker="2 · X" data-figure="left" data-box="muted" }\n')
        self.assert_clean()

    def test_a_class_the_theme_does_not_offer_is_named(self):
        self.layout_page('<div class="px-wide px-dark" markdown>\nText.\n</div>\n\nA line.\n{ .px-leed }\n')
        self.assert_flags("part.md:9: unknown class `px-dark`", "part.md:14: unknown class `px-leed`", "a page may use px-bare")

    def test_every_page_class_has_a_rule_or_a_use_in_the_theme(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import check_docs  # noqa: E402  (reads parallax.toml only when run)
        theme = "".join(p.read_text() for p in (SCRIPT.parents[1] / "pages").rglob("*") if p.suffix in (".css", ".js"))
        for name in check_docs.PAGE_CLASSES:
            self.assertRegex(theme, rf"[.\"' ]{name}\b", name)

    def test_a_user_guide_page_without_a_kicker_is_named(self):
        self.write("docs/parallax/pages/user-guide/part.md", "# Part\n\nCode: `src/pkg/core.py`\n\n## The parts\n\nProse.\n")
        self.assert_flags("user-guide/part.md:1: this User Guide page has no `data-kicker`", "to the end of each `##` title")

    def test_a_story_or_an_unfilled_template_needs_no_kicker(self):
        self.write("docs/parallax/pages/user-guide/part.md", "# Part\n\nCode: `src/pkg/core.py`\n\n"
                   '<div class="parallax-story" markdown>\n</div>\n')
        self.write("docs/parallax/pages/user-guide/index.md", "# Home\n\n<!-- parallax: the home chapter. -->\n")
        out = self.run_check()
        self.assertNotIn("no `data-kicker`", out.stdout)

    def test_a_code_line_under_a_section_is_named(self):
        self.layout_page("Source: `src/pkg/core.py`\n")
        self.assert_flags("part.md:9: move the `Source:` line above the page's `#` title")

    def test_malformed_toml_reports_clearly(self):
        self.write("docs/parallax/parallax.toml", "= nonsense [\n")
        self.assert_flags("parallax.toml")


if __name__ == "__main__":
    unittest.main()
