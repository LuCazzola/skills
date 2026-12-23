---
name: init
description: Use to give a repo Parallax docs, in a new repo or one with existing docs, and again after a plugin update to bring a repo that has them up to date.
disable-model-invocation: true
---

# Setup

**The code is the oracle, docs follow, and neither implies correctness.** Setup never changes
code. Templates are in `templates/`, two levels above this skill's base directory.

If `docs/parallax/parallax.toml` exists, the repo is already set up: do "Update" at the end of
this file, and none of steps 1 to 8.

## 1. Look

Read the repo: language, source roots, docs, `CLAUDE.md`, remote and visibility
(`gh repo view --json visibility`), default branch, generated files that are neither
ignored by git nor source (logs, lockfiles), the logo (an image named `logo`, or the first image
of the README), and whether azimuth is set up (`.skills/azimuth/azimuth.toml`). Check `python3 --version`: below 3.11 the hook and
checks do not run, so tell the user first. Done when you can name each.

## 2. Ask

Ask all of these in one message, and wait for the answers.

- **Hosting.** GitHub Actions (recommended), local, or elsewhere, and if elsewhere, the target.
  If the repo is private, say this first: Pages on a private repo needs a paid plan, and the site
  is normally public anyway unless on Enterprise, so internals would be published. Then offer the
  way that needs no paid plan: `publish.py` checks the built site for leaks and pushes it to a
  second, public repository (`<docs organisation>/<project>`), from the user's computer
  (recommended: it costs no Actions minutes) or from Actions. Ask for that repository's name and for
  the words that must never be on the site.
- **Existing docs**, only if the repo has them. Port everything into Parallax (recommended), keep
  both side by side (existing docs stay where they are), or abort. If a public site is involved and
  the choice is to port, warn that both guides would be published with it. If the repo already
  publishes to Pages, warn that one repo has one Pages site, so side by side needs local or
  elsewhere hosting.

- **The style of the User Guide.** Short sentences in the manner of ASD-STE100 (recommended, the
  default): one fact in each sentence, 20 words at most, active voice, one word for one thing, a
  repository word explained where it first appears, and examples a reader can check. Or free prose.
  Say what the choice does: with the style, `parallax:sync` writes every new page that way and
  `parallax:dive` reports sentences over 20 words.

- **The logo**, only if you found one: name the file and ask whether it is the project's logo.
  The site's palette starts from it.

On abort, stop with the working tree unchanged.

For side by side, if the existing site builds from `docs/`, it will also publish `docs/parallax/`.
Name the one-line exclude its config needs, and ask to add it. It is the only change to that site.

## 3. Show the mapping

Port only. If existing docs have uncommitted changes, ask the user to commit them first, so nothing
here can lose them. Then present a table of every current page and where it goes under
`docs/parallax/pages/`, grouped by meaning, and wait for approval. Every page appears in it.

## 4. Write

Everything Parallax builds lives in `docs/parallax/`. Two things must live outside it: the workflow
in `.github/workflows/`, and the stub in `CLAUDE.md`.

1. Copy `templates/docs/parallax/` into the repo. Fill `{{site_name}}` (the existing site's name, if
   there is one), `{{repo_url}}` (drop the line if there is no remote), `{{source_root}}`. Set `ignore` in `docs/parallax/parallax.toml` to the
   generated files you found, and `user_guide_style` to the answer (`"ste100"` or `"free"`). Ported
   pages that do not follow the style yet go under `style_pending`; they leave the list one by one
   as they are rewritten, never in bulk.
2. Hosting: Actions copies `templates/.github/workflows/docs.yml`, filling `{{default_branch}}`; if
   that file exists, ask for another name rather than replacing it. Local relies on
   `docs/parallax/tools/serve.py`. Elsewhere records the target and the build command in `testing.md`.
   Another repository: write the `[publish]` table at the end of `parallax.toml`, with
   `repository` and `forbidden`, and put `python3 docs/parallax/tools/publish.py` in `testing.md`.
   Drop `repo_url` from `mkdocs.yml` when the code is private. Only when Actions publishes, copy
   `templates/.github/workflows/docs-publish.yml` and fill it; with `.` as the source root, delete
   its `paths:`. Creating the public repository, `--setup` and the first publish are the user's to
   run: give the commands. Never add an `allow` entry yourself: show the leak and ask.
   Delete `docs/parallax/docker-compose.yml` unless the hosting is local and the repo uses Docker.
3. Python: add one `docs/parallax/pages/api/<package/as/path>/index.md` per package, with
   a `::: <package>` block per module, and list each under an `API` section at the end of the nav. Other languages: use a generator
   if one fits, otherwise remove `mkdocstrings` and rely on the map.
4. Port by moving pages to the approved places with `git mv`, meaning unchanged. Convert other
   formats (`.rst`, `.mdx`) to Markdown, keeping every statement; a file the site cannot render does
   not count as ported. A leftover config such as a root `mkdocs.yml` goes in the mapping, and is
   removed only if the user approves.
5. **The look.** With a logo, copy it to `docs/parallax/pages/assets/` and set `theme.logo` in
   `mkdocs.yml`. Then fill `stylesheets/palette.css` from it:
   - The two most prominent colours of the logo that are not grey become the leads,
     `--px-lead-1` and `--px-lead-2`. A logo with one colour gives one lead; keep the template's
     second.
   - For each lead, a deeper step (`-deep`) dark enough for text on white, and a tint (`-tint`)
     light enough for a soft fill. The ink is the logo's darkest colour, or near black.
   - `--px-accent` is one more hue, far from both leads, for a third series in data.
   - The dark scheme gets lighter steps of the same hues.
   - `--px-heading-font` is a face that fits the logo's lettering, imported at the top of the
     file, or `inherit`.

   `check_docs.py` fails when a colour that holds text has less than 4.5:1 on its ground. Without
   a logo, keep the template's palette.
6. **Ideas.** With azimuth, keep the nav entry `Ideas: ideas.md`, after the User Guide:
   `tools/ideas.py` writes that page from azimuth's table before each build (`serve.py` runs it),
   and git ignores it. Without azimuth, delete the nav entry: `tools/ideas.py` then does nothing.
7. **An explorer**, only when the user asks for one: `python3 docs/parallax/tools/explorer.py --setup`.
   Never install the tool: show the command that it prints. Then write no `agent-guide/map.md`: delete the
   template's page, its nav entry, and its row and mention in `agent-guide/index.md`. Delete no map that a person wrote.
8. Fill the guides from the code, following the page comments in the templates and the writing
   rules in `parallax:sync`. Create pages only for things that exist, and delete template pages with
   nothing to say, with their nav entries. Group by meaning, and give each section an index saying
   why it exists. Remove the `<!-- parallax: -->` comments you fill. Check each statement you write
   against the code.

## 5. Keep the reasons honest

Code shows what happens, not why. Every reason in the User Guide is one of:

- **Written by a person** in the existing docs: keep it as confirmed, unless the code contradicts it.
- **Given by the user:** confirmed.
- **Inferred by you:** mark it, and only a person's word removes the mark.

```markdown
!!! warning "Inferred, not confirmed"
    <the reason>
```

## 6. Add the stub

1. Add `templates/CLAUDE-stub.md` to `CLAUDE.md`, creating the file if absent, replacing anything
   already between the `parallax:` markers. If `CLAUDE.md` holds other doc rules, propose
   replacing them with the stub; leave them in place until the user agrees.

## 7. Report drift

Moved pages keep their statements, including wrong ones. Run the whole-repo pass of
`parallax:dive` and bring its drift report to the user, grouped by likely cause. Nothing in it is
rewritten before their decision, and the outcome is a docs edit or a recorded suspicion.

## 8. Finish

1. Run `python3 docs/parallax/tools/check_docs.py` and the strict build from
   `docs/parallax/pages/agent-guide/testing.md`. Anything still failing belongs in the drift report.
2. Report what changed, tell the user they can preview with
   `python3 docs/parallax/tools/serve.py`, then list every inferred reason and ask the user to confirm or correct it.
   For Actions, add that Pages' source must be set to GitHub Actions in the repo's settings.
3. Record the plugin version: `python3 <plugin>/scripts/compare.py --stamp`, where `<plugin>` is
   two levels above this skill's base directory. It writes `version` into `parallax.toml`.

A repo set up before tickets left parallax still has `docs/parallax/tools/open_ticket.py` and a
Tickets section. Leave them as they are and tell the user that `azimuth:init` moves them.

## Update

For a repo that already has `docs/parallax/parallax.toml`. Nothing changes before the user says
yes to it. `<plugin>` is two levels above this skill's base directory.

1. **Compare.** Run `python3 <plugin>/scripts/compare.py`. It prints the version that set up the
   repo, the plugin's version, and one line per installed file:

   | State | Meaning | What to propose |
   |---|---|---|
   | `same`, `absent` | The template, or an optional file the repo does not use | Nothing |
   | `new` | The template has it, the repo does not | Add it |
   | `update` | The file is an earlier release's template; nobody changed it | Replace it |
   | `behind` | An earlier release's template, left old at the last update; the template did not change since | Name it in one line; replace it on a yes |
   | `yours` | The user changed it; the template did not change | Leave it |
   | `changed` | The user changed it and the template changed too | Show `--diff <path>`, then ask |

   It also lists the lines `mkdocs.yml` lacks and the keys `parallax.toml` lacks. Those two files
   hold the repo's own nav and settings: add what is missing by hand, reading the template around
   each line, and never replace the file.
2. **Show three lists and ask once:** the same; changed by the user; new or changed in the
   templates. Name the `behind` files in one more line. For each `changed` file show the diff and say what the user's change does. Say what
   each new piece brings in one line. The style key is a question, the one in step 2 of setup:
   with `"ste100"`, every existing User Guide page goes under `style_pending`. A new
   `palette.css` is filled from the logo as step 4.5 of setup says, and `pages/ideas.md` is added
   only with azimuth (step 4.6); both go in this one question.
3. **Apply what the user accepts:** `python3 <plugin>/scripts/compare.py --apply <path>…`. It
   keeps the values setup filled in (the branch in the workflow). For a `changed` file the user
   wants, merge their change into the new template by hand and show the result.
4. **Check the pages against the current writing rules** in `parallax:sync`: the home chapter,
   the parts of a User Guide page (its `description` among them), the picture rules, and the
   style when the repo follows it (`python3 docs/parallax/tools/check_docs.py --style`). Bring one list to the user, as the drift
   report does: each page that falls short and what it lacks. No page is rewritten before the
   user decides; a page they defer stays as it is.
5. **Finish.** Run `python3 docs/parallax/tools/check_docs.py` and the strict build. A check that
   is stricter than before can fail on pages that passed: list those failures, do not hide them.
   Then `python3 <plugin>/scripts/compare.py --stamp` sets `version`. Report what changed, what
   the user left, and what is still open.
