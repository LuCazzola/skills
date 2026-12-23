"""Runs the shipped publish script on a throwaway repository, against a local bare repository that
stands for the public one. `gh` and `ssh` are fakes on PATH: no test reaches GitHub."""
import gzip
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "templates/docs/parallax/tools/publish.py"
PAGE = "<!doctype html><title>x</title><p>Hello.</p>\n"
# Written in parts, so that no scanner takes this file for a leak.
AWS = "AKIA" + "QWERTYUIOP123456"
GITHUB = "ghp_" + "a1B2" * 9


class Publish(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.bare, self.bin = self.root / "code", self.root / "o/site.git", self.root / "bin"
        self.bin.mkdir()
        home = self.root / "home"
        home.mkdir()
        # A person's own Git settings that must not reach the public commit.
        (home / ".gitconfig").write_text("[user]\nname = Real Person\nemail = real@person.org\n[commit]\ngpgsign = true\n"
                                         f"[core]\nexcludesFile = {home}/ignore\n")
        (home / "ignore").write_text("*.css\n")
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith("GIT_") and k not in ("GITHUB_ACTIONS", "PARALLAX_PUBLISH_KEY")}
        self.env.update(HOME=str(home), PATH=f"{self.bin}:{os.environ['PATH']}", TZ="Asia/Tokyo", LOG=str(self.root / "log"))
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.bare)], check=True)
        self.write("docs/parallax/mkdocs.yml", "site_name: x\n")
        self.write("docs/parallax/pages/user-guide/part.md", "# Part\n")
        self.write("docs/parallax/tools/check_docs.py", "")
        # Stands for the build: puts the folder `built` where -d says.
        self.write("docs/parallax/tools/serve.py", "import os, shutil, sys\nassert 'PARALLAX_PUBLISH_KEY' not in os.environ\n"
                   "shutil.copytree('built', sys.argv[sys.argv.index('-d') + 1], symlinks=True)\n")
        shutil.copy(SCRIPT, self.repo / "docs/parallax/tools/publish.py")
        self.site("index.html", PAGE)
        self.config()
        self.git("init", "-q", "-b", "trunk")
        self.git("remote", "add", "origin", "https://github.com/o/code.git")
        self.git("add", "-A")
        self.git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "secret plan: buy the moon")

    def write(self, rel, text, root=None):
        path = (root or self.repo) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text) if isinstance(text, bytes) else path.write_text(text)

    def site(self, rel, text):
        self.write(rel, text, self.repo / "built")

    def config(self, more="", repository=None):
        self.write("docs/parallax/parallax.toml", 'source_roots = ["src"]\n[publish]\n'
                   f'repository = "{repository or self.bare}"\n{more}')

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, env=self.env, check=True, capture_output=True, text=True).stdout

    def run_it(self, *args, **env):
        return subprocess.run([sys.executable, "docs/parallax/tools/publish.py", *args], cwd=self.repo,
                              env={**self.env, **env}, capture_output=True, text=True)

    def published(self):
        return self.git("ls-tree", "-r", "--name-only", "main", cwd=self.bare).split()

    def assert_published(self, out):
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def assert_stopped(self, out, *needles):
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        for needle in needles:
            self.assertIn(needle, out.stdout + out.stderr)
        self.assertEqual(self.git("branch", cwd=self.bare), "", "something was pushed")

    def assert_leak(self, text, what, rel="user-guide/part/index.html", hidden=None):
        """`text` on line 2 of a page stops the copy, and the message never shows it whole."""
        self.site(rel, "<p>one</p>\n<p>" + text + "</p>\n")
        out = self.run_it()
        self.assert_stopped(out, f"{rel}:2: {what}")
        self.assertNotIn(hidden or text, out.stdout + out.stderr)
        (self.repo / "built" / rel).unlink()

    def assert_no_leak(self, text, rel="a/index.html"):
        self.site(rel, text)
        out = self.run_it("--check")
        self.assertEqual(out.returncode, 0, f"{text}\n{out.stdout}{out.stderr}")

    # ---- the setting

    def test_without_the_table_nothing_is_published(self):
        self.write("docs/parallax/parallax.toml", 'source_roots = ["src"]\n')
        self.assert_stopped(self.run_it(), "no [publish] table")

    def test_a_misspelled_key_is_refused_because_it_would_switch_a_protection_off(self):
        self.config('forbiden = ["orca"]\n')
        self.assert_stopped(self.run_it(), "unknown key `forbiden`")

    def test_the_projects_own_repository_is_refused(self):
        self.config(repository="O/Code")
        self.assert_stopped(self.run_it(), "this project's own repository")

    # ---- the copy

    def test_the_public_repository_gets_the_built_site_and_nothing_else(self):
        self.site("assets/a.css", "a{}\n")
        self.assert_published(self.run_it())
        self.assertEqual(self.published(), [".nojekyll", "assets/a.css", "index.html"])

    def test_the_commit_says_nothing_about_the_person_or_the_project(self):
        self.assert_published(self.run_it(GIT_DIR=str(self.repo / ".git")))  # as from a Git hook
        log = self.git("log", "--format=%an|%ae|%cn|%ce|%ad|%B", "main", cwd=self.bare)
        self.assertTrue(log.startswith("Docs|noreply@parallax.invalid|Docs|noreply@parallax.invalid|"), log)
        self.assertIn("+0000|Update the site", log)
        for private in ("Real Person", "person.org", "moon", "code", self.git("rev-parse", "HEAD").strip()[:7]):
            self.assertNotIn(private, log)

    def test_a_page_that_is_gone_goes_from_the_public_repository_and_a_cname_stays(self):
        self.site("old/index.html", PAGE)
        self.assert_published(self.run_it())
        clone = self.root / "clone"
        self.git("clone", "-q", str(self.bare), str(clone))
        self.write("CNAME", "docs.site.org\n", clone)
        self.git("add", "-A", cwd=clone)
        self.git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "domain", cwd=clone)
        self.git("push", "-q", cwd=clone)
        shutil.rmtree(self.repo / "built/old")
        self.assert_published(self.run_it())
        self.assertEqual(self.published(), [".nojekyll", "CNAME", "index.html"])

    def test_the_same_site_again_makes_no_commit(self):
        self.run_it()
        out = self.run_it()
        self.assert_published(out)
        self.assertIn("up to date", out.stdout)
        self.assertEqual(self.git("rev-list", "--count", "main", cwd=self.bare).strip(), "1")

    def test_a_repository_with_other_content_is_not_replaced(self):
        work = self.root / "other"
        self.write("src/main.c", "int main;\n", work)
        self.git("init", "-q", "-b", "main", cwd=work)
        self.git("add", "-A", cwd=work)
        self.git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "x", cwd=work)
        self.git("push", "-q", str(self.bare), "main", cwd=work)
        out = self.run_it()
        self.assertEqual(out.returncode, 1)
        self.assertIn("files that parallax did not put there", out.stderr)
        self.assertEqual(self.published(), ["src/main.c"])

    def test_check_pushes_nothing(self):
        out = self.run_it("--check")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertEqual(self.git("branch", cwd=self.bare), "")

    def test_a_failed_docs_check_or_build_stops_it(self):
        self.write("docs/parallax/tools/check_docs.py", "raise SystemExit(1)\n")
        self.assert_stopped(self.run_it(), "check_docs.py failed")

    def test_a_site_built_before_is_used_and_checked_all_the_same(self):
        self.write("docs/parallax/tools/serve.py", "raise SystemExit(1)\n")
        self.site("index.html", PAGE + GITHUB)
        self.assert_stopped(self.run_it("--site", "built"), "a key or token")
        self.site("index.html", PAGE)
        self.assert_published(self.run_it("--site", "built"))

    # ---- the leak check

    def test_known_keys_and_tokens(self):
        for key in (AWS, GITHUB, "sk-ant-" + "api03-" + "Ab1-" * 8, "xoxb-" + "123456789012-abc", "glpat-" + "a1" * 10,
                    "AIza" + "b" * 35, "hf_" + "Q" * 34, "eyJ" + "a" * 12 + ".eyJ" + "b" * 12 + "." + "c" * 12):
            self.assert_leak(key, "a key or token")

    def test_a_private_key_block(self):
        self.assert_leak("-----BEGIN " + "OPENSSH PRIVATE KEY-----", "a private key")

    def test_a_password_in_a_url(self):
        self.assert_leak("postgres://app:hunter2@db.site.org/x", "a password in a URL", hidden="hunter2")

    def test_an_e_mail_address(self):
        self.assert_leak("mail jane.doe@company.org now", "an e-mail address", hidden="jane.doe@company.org")

    def test_a_home_path(self):
        for path in ("/home/jdoe/work", "/Users/jdoe/x", "C:\\Users\\jdoe\\x"):
            self.assert_leak(path, "a home path")

    def test_the_path_of_this_repository(self):
        self.assert_leak(f"see {self.repo}/src", "a path of this computer", hidden=str(self.repo))

    def test_private_addresses(self):
        for ip in ("10.0.3.17", "192.168.1.20", "172.20.0.4", "100.101.5.6", "fd12:3456:789a::1"):
            self.assert_leak(f"at {ip}.", "a private IP address", hidden=ip)

    def test_an_internal_host(self):
        for host in ("build7.corp", "git.team.internal", "nas.local", "db.lan"):
            self.assert_leak(f"on {host}, port 22", "an internal host name", hidden=host)

    def test_what_a_tag_or_an_escape_splits_is_still_found(self):
        self.assert_leak("jane<b>.doe</b>@company.org", "an e-mail address")
        self.assert_leak("&#106;ane&#64;company&#46;org", "an e-mail address")
        self.site("search.json", '{"a": "\\u003cb\\u003e\\/home\\/jdoe\\/x"}\n')
        self.assert_stopped(self.run_it(), "search.json:1: a home path")

    def test_what_is_inside_a_picture_or_a_packed_file(self):
        self.site("a.png", b"\x89PNG\x00\x01Author /home/jdoe/art\x00\xff")
        self.site("b.xml.gz", gzip.compress(b"<a>jane@company.org</a>"))
        self.site("objects.inv", b"# Sphinx\n# Project: x\n# Version:\n# zlib\n" + zlib.compress(b"nas.local"))
        self.assert_stopped(self.run_it(), "a.png:1: a home path", "b.xml.gz:1: an e-mail", "objects.inv:5: an internal host")

    def test_files_that_are_no_site_files(self):
        for name in ("notes.md", "deploy.py", ".env", "id_rsa", "bundle.js.map"):
            self.site(name, "x\n")
        (self.repo / "built/link.html").symlink_to("/etc/hostname")
        out = self.run_it()
        self.assert_stopped(out, "notes.md: no site file", "deploy.py: no site file", ".env: no site file",
                            "id_rsa: no site file", "bundle.js.map: a source map", "link.html: a link to another file")

    def test_a_source_map_inside_a_script(self):
        self.site("a.js", "x\n//# sourceMappingURL=data:application/json;base64,eyJ2ZXJzaW9u\n")
        self.assert_stopped(self.run_it(), "a.js:2: a source map")

    def test_a_forbidden_word_is_found_in_text_and_names_and_never_printed(self):
        self.config('forbidden = ["Project Moon", "orca"]\n')
        self.site("orca-plan/index.html", "<p>the OrcaClient</p>\n<p>project <b>moon</b></p>\n")
        out = self.run_it()
        self.assert_stopped(out, "forbidden word 2 of [publish], in the file's name", "index.html:1: forbidden word 2",
                            "index.html:2: forbidden word 1")
        self.assertNotIn("project moon", (out.stdout + out.stderr).lower())

    def test_the_message_names_the_page_to_correct(self):
        self.site("user-guide/part/index.html", GITHUB)
        self.assert_stopped(self.run_it(), "(from docs/parallax/pages/user-guide/part.md)")

    def test_what_only_looks_like_a_leak_passes(self):
        for text in ("me@example.com and git@github.com:o/x.git", "/home/user/x and /home/you", "https://site.org/home/start",
                     "icon@2x.png and mermaid@11.10.0", "0.0.0.0, 127.0.0.1:8000, 8.8.8.8, version 10.2.1",
                     '<path d="M1 10.5.3.2 4"/>', "threading.local() and .claude/settings.local.json", "a task-of-many-words-here-1",
                     "https://site.org:8080/a@b"):
            self.assert_no_leak(text)
        self.assert_no_leak("let x = e.local, y = t.internal;", rel="a.js")

    # ---- the allow list

    def test_an_allowed_leak_passes_only_with_its_reason(self):
        self.site("a/index.html", "help@company.org")
        self.config('[[publish.allow]]\nmatch = "help@company.org"\n')
        self.assert_stopped(self.run_it(), "allow entry 1", "a `reason`")
        self.config('[[publish.allow]]\nmatch = "help@company.org"\nreason = "the support address"\n')
        self.assert_published(self.run_it())

    def test_an_allow_entry_covers_its_text_and_its_file_only(self):
        self.site("a/index.html", "help@company.org")
        self.site("b/index.html", "jane@company.org")
        self.config('[[publish.allow]]\nmatch = "help@company.org"\nreason = "support"\nfile = "a/*"\n')
        out = self.run_it()
        self.assert_stopped(out, "b/index.html:1")
        self.assertNotIn("a/index.html:1", out.stdout)
        self.site("b/index.html", "help@company.org")
        self.assert_stopped(self.run_it(), "b/index.html:1")

    # ---- the warnings

    def test_links_into_the_projects_repository_are_named_and_stop_nothing(self):
        self.site("a/index.html", '<a href="https://github.com/o/code/blob/x/a.py">a</a>')
        out = self.run_it()
        self.assert_published(out)
        self.assertIn("warning: 1 pages link to this project's own repository", out.stdout)

    # ---- GitHub: the key and the address

    def fake(self, name, body):
        self.write(name, "#!/bin/sh\n" + body, self.bin)
        (self.bin / name).chmod(0o755)

    def test_the_key_goes_to_ssh_only_for_the_push_and_is_then_gone(self):
        self.config(repository="o/site")
        # A stand-in for GitHub: runs the Git command it is asked for on the local bare repository.
        self.fake("ssh", 'echo "$*" >> "$LOG"\nwhile [ $# -gt 1 ]; do [ "$1" = -i ] && { stat -c %a "$2"; cat "$2"; } >> "$LOG"; shift; done\n'
                  f"cd {self.root} && eval \"$1\"\n")
        out = self.run_it(PARALLAX_PUBLISH_KEY="THE-KEY")
        self.assert_published(out)
        log = (self.root / "log").read_text()
        self.assertIn("git@github.com", log)
        self.assertIn("StrictHostKeyChecking=yes", log)
        self.assertIn("\n600\nTHE-KEY\n", log)
        self.assertNotIn("THE-KEY", out.stdout + out.stderr)
        key = log.split(" -i ")[1].split()[0]
        self.assertFalse(Path(key).exists())
        self.assertIn("https://o.github.io/site/", out.stdout)

    def test_in_actions_an_empty_secret_is_named(self):
        self.config(repository="o/site")
        self.assert_stopped(self.run_it(GITHUB_ACTIONS="true"), "PARALLAX_PUBLISH_KEY is empty")

    @unittest.skipUnless(shutil.which("ssh-keygen"), "needs ssh-keygen")
    def test_setup_gives_the_private_key_to_gh_alone(self):
        self.config(repository="o/site")
        self.fake("gh", 'echo "$*" > "$LOG"\ncat > "$LOG.key"\n')
        temp = self.root / "temp"
        temp.mkdir()
        out = self.run_it("--setup", TMPDIR=str(temp))
        self.assert_published(out)
        private = (self.root / "log.key").read_text()
        self.assertEqual((self.root / "log").read_text(), "secret set PARALLAX_PUBLISH_KEY --repo o/code\n")
        self.assertIn("PRIVATE KEY", private)
        self.assertNotIn("PRIVATE KEY", out.stdout + out.stderr)
        self.assertNotIn(private.splitlines()[1], out.stdout + out.stderr)
        self.assertEqual([], list(temp.rglob("*")))
        self.assertNotIn("PRIVATE KEY", "".join(p.read_text(errors="replace") for p in self.repo.rglob("*")
                                                if p.is_file() and p.name != "publish.py"))
        self.assertRegex(out.stdout, r"Key:   ssh-ed25519 \S+ parallax-docs\n")  # no user@computer after it
        for step in ("github.com/new?owner=o&name=site", "o/site/settings/keys/new", "Allow write access", "o/site/settings/pages"):
            self.assertIn(step, out.stdout)

    @unittest.skipUnless(shutil.which("ssh-keygen"), "needs ssh-keygen")
    def test_setup_that_fails_says_so_and_keeps_no_key(self):
        self.config(repository="o/site")
        self.fake("gh", "echo no access >&2\nexit 1\n")
        out = self.run_it("--setup")
        self.assert_stopped(out, "no access")
        self.assertNotIn("ssh-ed25519", out.stdout)

    def test_setup_local_makes_no_key(self):
        self.config(repository="o/site")
        self.fake("gh", 'touch "$LOG"\n')
        self.fake("ssh-keygen", 'touch "$LOG"\n')
        out = self.run_it("--setup", "--local")
        self.assert_published(out)
        self.assertFalse((self.root / "log").exists())
        self.assertNotIn("deploy key", out.stdout)


class Workflow(unittest.TestCase):
    def test_only_the_last_step_has_the_key_and_the_checkout_keeps_no_login(self):
        text = (ROOT / "templates/.github/workflows/docs-publish.yml").read_text()
        self.assertEqual(text.count("secrets."), 1)
        self.assertGreater(text.index("secrets."), text.index("tools/publish.py --site"))
        self.assertIn("persist-credentials: false", text)
        self.assertNotIn("pull_request", text)


if __name__ == "__main__":
    unittest.main()
