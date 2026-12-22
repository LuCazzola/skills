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
layout: down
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
    "ring": "kind: flow\nlayout: ring\ncentre: one round\ncentre_note: 10 per second\nplay: true\nsteps:\n"
            "  - id: poll\n    label: Poll\n    note: poll()\n    tone: lead-2\n  - id: handle\n    label: Handle\n",
    "choices file": "kind: choices\nfile: src/pkg/core.py\nfile_note: one file per service\nlang: yaml\ntext: |\n"
                    "  store: {store}\n  workers: 4\n  {limit}\nvalues:\n  store: disk\n  limit: \"\"\n"
                    "note: The marked value is what each one changes.\ngroups:\n  - id: way\n    label: Two ways to change it\n"
                    "    pick: one-or-none\n    options:\n      - label: \"--store memory\"\n        text: The whole store block changes.\n"
                    "        sets:\n          store: memory\n      - label: \"--limit 32\"\n        text: One value.\n"
                    "        sets:\n          limit: \"# limit: 32\"\n",
    "choices command": "kind: choices\ntext: \"app run{mode}{parts}\"\nvalues:\n  mode: \"\"\n  parts: \"\"\nsame: \"# the defaults\"\n"
                       "groups:\n  - id: mode\n    label: Mode\n    pick: one\n    options:\n      - label: fast\n      - label: safe\n"
                       "        sets:\n          mode: \" --safe\"\n  - id: parts\n    label: Parts\n    pick: many\n"
                       "    count: \"{n} bytes per record\"\n    form: \" --parts [{picked}]\"\n    bar: true\n    options:\n"
                       "      - label: header\n        width: 4\n        tone: deep\n        fixed: true\n        note: required\n"
                       "      - label: body\n        width: 8\n        tone: lead-1\n",
    "cards": "kind: cards\ncards:\n  - title: Store\n    chips: [disk, memory]\n    picked: [disk]\n    tone: deep\n"
             "    code: src/pkg/core.py\n  - title: Queue\n    text: One per worker.\n",
    "key cards": "kind: cards\nedge: left\ntitles: code\ncards:\n  - title: paths\n    text: where the files are\n    tone: muted\n"
                 "  - title: loader\n    text: batch 16\n    tone: lead-2\n",
    "chapters": "kind: cards\nfrom: chapters\n",
    "notes": "kind: cards\nlayout: stack\nfilter: folder\nclamp: 240\ncards:\n  - id: note-ab12\n    badge: ab12\n    tone: lead-2\n"
             "    meta: noticed 2026-12-20\n    tags:\n      - src/pkg/core.py\n      - .github/ci.yml\n    text: |\n"
             "      Let `run` take a seed: one per worker.\n  - title: Queue\n    tags: [tools/b.py]\n",
    "cells": "kind: cells\nsteps: 20\nrun: Replay\nslider: requests left\nnoise: fade\nkey: words\nselected: mixed\nlegend:\n"
             "  P:\n    label: pinned\n    tone: lead-2\n    fixed: true\n  C:\n    label: cached\n  M:\n    label: moving over\n"
             "    ramp: [lead-1, accent]\ncases:\n  - label: warm\n    rows:\n      - cells: PPCC\n        label: slots\n"
             "  - label: mixed\n    text: The cache moves to the new origin.\n    rows:\n      - cells: PMMMMC\n",
    "groups": "kind: cells\nselected: body\ngroups:\n  - id: head\n    label: header\n    width: 4\n    tone: lead-1\n"
              "    code: src/pkg/core.py\n  - id: body\n    label: body\n    width: 12\n    text: The payload.\n",
    "status": "kind: status\nmodes: [fast-path, slow-path]\nlegend:\n  runs: lead-1\n  not-applicable:\n    label: n/a\n"
              "    tone: muted\nitems:\n  - label: size\n    states:\n      fast-path: runs\n      slow-path: not-applicable\n",
    "measures": "kind: status\nlayout: list\nitems:\n  - label: p50\n    value: 12 ms\n  - label: p99\n    value: 80 ms\n    tone: lead-2\n",
    "keys": "kind: status\nlayout: list\nlabels: code\nlegend:\n  match: deep\n  refused:\n    label: \"differs: refused\"\n"
            "    tone: lead-2\nitems:\n  - label: timeout\n    state: match\n  - label: retries\n    state: refused\n",
    "matrix": "kind: matrix\nlabels: [a, b]\nmark: a\nrows:\n  - [0, 1]\n  - [1, 0]\n",
    "colour matrix": "kind: matrix\ntitle: Hops between two workers, the darker the closer\nlabels: [a, b, c]\nshade: down\n"
                     "numbers: false\nheaders: false\nrows:\n  - [0, 1, 2]\n  - [1, 0, 1]\n  - [2, 1, 0]\n",
    "table matrix": "kind: matrix\nlabels: [read, write]\ncolumns: [Request, cache, disk, Writes]\ntones:\n  yes: lead-1\n"
                    "  no: lead-2\nrows:\n  - [yes, no, \"`a.log, b.log`\"]\n  - [no, yes, nothing]\n",
    "number line": "kind: plot\nx:\n  min: 0\n  max: 4\nmarks:\n  - label: cold · 0\n    x: 0\n    tone: muted\n"
                   "  - label: warm · 1\n    x: 1\n  - label: factor\n    x: 1 + k\n    tone: lead-2\n"
                   "param:\n  name: k\n  label: retries k\n  min: 0\n  max: 3\n  step: 0.5\n  value: 1\n",
    "sketches": "kind: compare\nnote: The gap is drawn larger than it is.\nbefore:\n  label: \"Cache: 0 misses\"\n  tone: lead-1\n"
                "  svg: |\n    <svg viewBox=\"0 0 100 40\"><line class=\"s0\" x1=\"10\" y1=\"20\" x2=\"90\" y2=\"20\"/></svg>\n"
                "after:\n  label: \"Disk: 3 misses\"\n  tone: lead-2\n"
                "  svg: |\n    <svg viewBox=\"0 0 100 40\"><line class=\"s0\" x1=\"10\" y1=\"20\" x2=\"90\" y2=\"30\"/></svg>\n",
    "facts": "kind: tabs\ntabs:\n  - label: memory\n    lang: plain\n    text: Kept in the process.\n"
             "    facts: \"survives restart: no · shared: no\"\n  - label: disk\n    lang: plain\n    text: Written to a file.\n"
             "    facts: \"survives restart: yes · shared: yes\"\n",
    "row flow": "kind: flow\nlayout: row\nselected: send\nabove:\n  label: Config\n  code: src/pkg/core.py\n  text: names every step\n"
                "  link: \"#config\"\nsteps:\n  - id: read\n    label: Read\n    note: read()\n    text: \"Reads it: header first.\"\n"
                "    fields:\n      Writes: tmp/*.part\n  - id: send\n    label: Send\n    tone: lead-2\n    link: \"#send\"\n",
    "chain flow": "kind: flow\nlayout: cards\nvariants_label: Queue of\nvariants:\n  - label: small\n    note: Two steps.\n  - large\n"
                  "forward: apply\nback: undo\nends:\n  - label: raw\n    note: as it came\n  - label: done\nsteps:\n"
                  "  - id: trim\n    label: trim\n    tag: each file\n    tone: lead-2\n    caption: Measured for each file.\n    state: raw\n"
                  "    text: Cuts the blank lines.\n  - id: split\n    label: split\n    only: [large]\n    text: Splits it.\n",
    "two-way flow": "kind: flow\nlayout: two-way\nforward: Out\nback: Back\nturn: the worker answers\nsteps:\n  - id: ask\n    label: Ask\n"
                    "  - id: queue\n    label: Queue\n    via: [enqueue, step 1]\n  - id: answer\n    label: Answer\n    way: back\n"
                    "  - id: reply\n    label: Reply\n    way: back\n    via: send\n",
    "tree flow": "kind: flow\nlayout: tree\nsteps:\n  - id: origin\n    label: Origin\n    note: the one copy\n  - id: cache\n"
                 "    label: Cache\n    value: within 1 s\n  - id: replica\n    label: Replica\n    value: within 1 min\n",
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

    def test_every_example_in_the_skill_is_sound(self):
        import re
        skill = Path(__file__).resolve().parents[1] / "skills/sync"
        docs = [skill / "SKILL.md", *sorted((skill / "blocks").glob("*.md"))]
        kinds = set()
        for doc in docs:
            for text in re.findall(r"^```parallax\n(.*?)^```", doc.read_text(), re.S | re.M):
                problems, _ = blocks.check(text, lambda p: True, lambda p: p, lambda s, m: False)
                self.assertEqual(problems, [], f"{doc.name}: {text[:40]}")
                kinds.add(blocks.parse(text)["kind"])
        self.assertEqual(kinds, set(blocks.KINDS), "one reference file per kind, each with an example")
        self.assertEqual({d.stem for d in docs[1:]}, set(blocks.KINDS))

    def test_groups_give_their_ids(self):
        self.assertEqual(self.check(SAMPLES["groups"])[1], ["head", "body"])

    def test_the_old_names_are_gone(self):
        self.assertIn("`kind` must be one of", self.check(SAMPLES["groups"].replace("kind: cells", "kind: layout"))[0][0])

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

    def test_new_kinds_name_their_faults(self):
        bad = {
            "cards": (SAMPLES["cards"].replace("picked: [disk]", "picked: [tape]"), "`picked` names `tape`"),
            "cards layout": (SAMPLES["cards"] + "layout: table\n", "`layout` must be `grid`, `list` or `stack`"),
            "cards edge": (SAMPLES["key cards"].replace("edge: left", "edge: bottom"), "`edge` must be"),
            "cards from": ("kind: cards\nfrom: sections\n", "`from` must be `chapters`"),
            "cards from and cards": (SAMPLES["chapters"] + "cards:\n  - title: a\n", "leave out `cards`"),
            "cards none": ("kind: cards\ntitle: empty\n", "`cards` must list at least one card"),
            "card empty": ("kind: cards\ncards:\n  - tone: deep\n", "needs a `title`, a `badge` or a `text`"),
            "card id": (SAMPLES["notes"].replace("id: note-ab12", "id: 12ab"), "`id` must be lower-case"),
            "cards clamp": (SAMPLES["notes"].replace("clamp: 240", "clamp: 5"), "`clamp` must be a whole number"),
            "cards filter": (SAMPLES["cards"] + "filter: tags\n", "no card has any"),
            "cells": (SAMPLES["cells"].replace("PPCC", "PPXC"), "the letters X are not in `legend`"),
            "cells selected": (SAMPLES["cells"].replace("selected: mixed", "selected: cold"), "`selected` names `cold`"),
            "cells ramp": (SAMPLES["cells"].replace("ramp: [lead-1, accent]", "ramp: [lead-1]"), "`ramp` must list two tones"),
            "cells noise": (SAMPLES["cells"].replace("noise: fade", "noise: blur"), "`noise` must be `fade` or `cells`"),
            "cells key": (SAMPLES["cells"].replace("key: words", "key: icons"), "`key` must be `words` or `swatches`"),
            "cells run": (SAMPLES["cells"].replace("steps: 20\n", ""), "`run` needs `steps`"),
            "cells both forms": (SAMPLES["groups"] + "cases:\n  - label: a\n    rows:\n      - cells: A\n", "either `groups` or"),
            "cells no form": ("kind: cells\ntitle: empty\n", "either `groups` or"),
            "groups steps": (SAMPLES["groups"] + "steps: 10\n", "`steps` belongs to the `cases` form"),
            "groups selected": (SAMPLES["groups"].replace("selected: body", "selected: tail"), "not a group id"),
            "status": (SAMPLES["status"].replace("      slow-path: not-applicable\n", ""), "a state for each mode"),
            "grid status": (SAMPLES["measures"].replace("layout: list", "layout: grid").replace("    value: 80 ms\n", ""), "lacks `state`"),
            "matrix": (SAMPLES["matrix"].replace("  - [1, 0]\n", ""), "`rows` must hold 2 rows"),
            "status labels": (SAMPLES["keys"].replace("labels: code", "labels: mono"), "`labels` must be `code`"),
            "item tone": (SAMPLES["measures"].replace("tone: lead-2", "tone: gold"), "item 2: `tone`"),
            "row width": (SAMPLES["table matrix"].replace("[no, yes, nothing]", "[no, yes]"), "`rows` must hold 2 rows of 3 values"),
            "too many columns": (SAMPLES["table matrix"].replace("[Request,", "[Request, extra,"), "`columns` must name the 3 columns"),
            "word tone": (SAMPLES["table matrix"].replace("yes: lead-1", "yes: green"), "tones `yes`: `tone`"),
            "shade": (SAMPLES["colour matrix"].replace("shade: down", "shade: left"), "`shade` must be"),
            "colour needs numbers": (SAMPLES["table matrix"] + "headers: false\ntitle: t\n", "need a matrix of numbers"),
            "colour needs a title": (SAMPLES["colour matrix"].replace("title: Hops between two workers, the darker the closer\n", ""), "needs a `title`"),
            "tone": (SAMPLES["ring"].replace("tone: lead-2", "tone: red"), "tone"),
            "flow layout": (SAMPLES["row flow"].replace("layout: row", "layout: grid"), "`layout` must be one of"),
            "flow direction": (SAMPLES["ring"] + "direction: down\n", "unknown key `direction`"),
            "flow key of another layout": (SAMPLES["tree flow"] + "turn: down\n", "`turn` is not read by `layout: tree`"),
            "flow step key of another layout": (SAMPLES["row flow"].replace("    tone: lead-2\n", "    value: 3 s\n"), "`value` is not read by `layout: row`"),
            "flow selected": (SAMPLES["row flow"].replace("selected: send", "selected: stop"), "`selected` names `stop`"),
            "flow selected still": (SAMPLES["tree flow"].replace("layout: tree", "layout: row") + "selected: cache\n", "this flow is still"),
            "flow link": (SAMPLES["row flow"].replace('link: "#send"', "link: guide/send.md"), "`link` must be `#anchor` or a page"),
            "flow ends": (SAMPLES["chain flow"].replace("  - label: done\n", ""), "`ends` lists two entries"),
            "flow way": (SAMPLES["two-way flow"].replace("way: back\n    via: send", "way: up\n    via: send"), "`way` can only be `back`"),
            "flow via": (SAMPLES["two-way flow"].replace("via: [enqueue, step 1]", "via: [a, b, c]"), "`via` is a word"),
            "flow fields": (SAMPLES["row flow"].replace("    fields:\n      Writes: tmp/*.part\n", "    fields: tmp\n"), "`fields` must map"),
            "flow variant": (SAMPLES["chain flow"].replace("only: [large]", "only: [huge]"), "`huge`, which is not in `variants`"),
            "flow variants label": (SAMPLES["tree flow"] + "variants_label: Kind\n", "there are none"),
            "choices hole": (SAMPLES["choices file"].replace("  limit: \"\"\n", ""), "the hole {limit}, which `values` does not give"),
            "choices sets": (SAMPLES["choices file"].replace("          store: memory", "          stores: memory"), "`sets` names {stores}"),
            "choices pick": (SAMPLES["choices file"].replace("pick: one-or-none", "pick: two"), "`pick` must be"),
            "choices form": (SAMPLES["choices command"].replace("[{picked}]", "[all]"), "`form` must hold {picked}"),
            "choices width": (SAMPLES["choices command"].replace("        width: 8\n", ""), "need a `width` on every option"),
            "choices file": (SAMPLES["choices file"].replace("file: src/pkg/core.py", "file: src/pkg/gone.yaml"), "`file`: missing path"),
            "line marks": (SAMPLES["number line"].replace("marks:", "nomarks:"), "`marks` must list its dots"),
            "line expr": (SAMPLES["number line"] + "expr: x\n", "`expr` needs `y`"),
            "line unknown": (SAMPLES["number line"].replace("1 + k", "1 + j"), "uses `j`"),
            "line no param": (SAMPLES["number line"].split("param:")[0], "needs a `param`"),
            "line mark x": (SAMPLES["number line"].replace("x: 0\n", "x: [0]\n"), "`x` must be a number"),
            "chart marks": (SAMPLES["plot"] + "marks:\n  - label: a\n    x: 1\n", "`marks` belong to a number line"),
            "mark tone": (SAMPLES["number line"].replace("tone: muted", "tone: red"), "tone"),
            "pane two": (SAMPLES["sketches"].replace("  tone: lead-1\n", "  tone: lead-1\n  text: zero\n"), "one of `image`, `text` or `svg`"),
            "pane svg": (SAMPLES["sketches"].replace("<svg viewBox=\"0 0 100 40\"><line class=\"s0\" x1=\"10\" y1=\"20\" x2=\"90\" y2=\"20\"/></svg>", "a line"), "inline <svg>"),
            "pane tone": (SAMPLES["sketches"].replace("tone: lead-2", "tone: gold"), "tone"),
            "facts": (SAMPLES["facts"].replace("facts: \"survives restart: yes · shared: yes\"", "facts: [a, b]"), "`facts` is one line"),
        }
        for name, (text, fault) in bad.items():
            self.assertIn(fault, " ".join(self.check(text)[0]), name)

    def test_two_variants_may_tell_one_step_each(self):
        twice = SAMPLES["chain flow"].replace("  - id: split\n    label: split\n    only: [large]\n",
                                               "  - id: trim\n    label: trim\n    only: [large]\n")
        self.assertIn("used twice", " ".join(self.check(twice)[0]))  # the first trim shows in both
        apart = twice.replace("    tone: lead-2\n", "    tone: lead-2\n    only: [small]\n", 1)
        self.assertEqual(self.check(apart)[0], [])

    def test_a_flow_link_names_a_page_of_the_pages_folder(self):
        text = SAMPLES["row flow"].replace('link: "#send"', "link: user-guide/send.md#retry")
        self.assertEqual(self.check(text, existing=("src/pkg/core.py", "user-guide/send.md"))[0], [])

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
        self.write("docs/parallax/pages/user-guide/loader.md", "# Loader { data-kicker=\"Loader\" }\n\nCode: `src/pkg/core.py`\n\n" + body)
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

    def custom(self, attrs='data-script="javascripts/figures/queue.js" role="img" aria-label="Requests wait in a queue."'):
        return ('<div class="parallax-story" data-label="Step by step" markdown>\n<div class="parallax-figure" markdown>\n'
                f'<div class="px-custom" {attrs}>\n<p>Requests wait in a queue.</p>\n</div>\n</div>\n'
                '<div class="parallax-steps" markdown>\n\n## 1) Read {#read data-caption="One request."}\n\nIt reads.\n\n'
                '## 2) Index {#index}\n\nIt indexes.\n\n</div>\n</div>\n')

    def test_a_story_with_a_custom_figure_passes(self):
        self.write("docs/parallax/pages/javascripts/figures/queue.js", "export default function mount(el) {}\n")
        out = self.page(self.custom())
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_a_custom_figure_needs_its_script_and_its_words(self):
        out = self.page(self.custom())
        self.assertIn("custom figure: missing script javascripts/figures/queue.js", out.stdout)
        out = self.page(self.custom('data-script="javascripts/figures/queue.js"'))
        self.assertIn("needs an `aria-label`", out.stdout)
        self.assertIn('needs `role="img"`', out.stdout)
        out = self.page(self.custom('role="img" aria-label="A queue."'))
        self.assertIn("needs `data-script`", out.stdout)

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
