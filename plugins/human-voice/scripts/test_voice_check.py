"""Tests for voice-check.py: one firing case and one clean control per rule.

Run: python3 -m pytest -q test_voice_check.py
VOICE_CHECK_PATH points the tests at another copy (how the mutation probe checks that a broken pattern goes red).
Banned words are written with one letter in a character class or split by concatenation, so this file doesn't trip
voice-check itself.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

import pytest

PATH = os.environ.get("VOICE_CHECK_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice-check.py"))
spec = importlib.util.spec_from_file_location("voice_check", PATH)
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)

EM = "—"
BANG = "\x21"


def rules(text, **kw):
    return [why for _, why in vc.scan_text(text, **kw)]


def hits(text, needle, **kw):
    return any(needle in why for why in rules(text, **kw))


# ---------------------------------------------------------------- every pattern compiles

def test_every_list_compiles():
    lists = [vc.CONTRACT, vc.CONTRACT_SOFT, vc.FILLER.values(), vc.TECH_TERMS, vc.CROWD, vc.NOT_Y, vc.ALLOWED_BANG,
             vc.WORDS, vc.CLUSTER, vc.PHRASES, vc.STRUCTURES, vc.PUNCT_HARD, vc.PUNCT_PLAIN, vc.FORMAT_LINE,
             vc.FORMAT_ANY]
    for lst in lists:
        for p in lst:
            re.compile(p)


# ---------------------------------------------------------------- hard rules: (text, rule fragment, clean control)

HARD = [
    (f"The plan {EM} long overdue {EM} starts Monday.", "em-dash", "The plan, long overdue, starts Monday."),
    ("The plan -- long overdue -- starts Monday.", "double hyphen", "The plan starts Monday."),
    ("We ship it ⭐ today.", "emoji", "We ship it today."),
    (f"It works{BANG}", "exclamation", "It works."),
    ("Pages run 2020–2024.", "en dash range", "Pages run 2020 to 2024."),
    ("It is ready.", "it's", "It's ready."),
    ("I am sure of it.", "I'm", "I'm sure of it."),
    ("We will see the result soon.", "we'll", "We'll see the result soon."),
    ("Here is the link to the file.", "here's", "Here's the link to the file."),
    ("They have reached the end.", "they've", "They've reached the end."),
    ("We d" + "elve into the data.", "filler", "We read the data."),
    ("This makes the flow seam" + "less for everyone.", "filler", "This makes the flow simple for everyone."),
    ("As you can see, the numbers rose.", "narrates", "The numbers rose."),
    ("Most people forget the date.", "audience", "Some applicants forget the date."),
    ("The video shows the lookup.", "point with", "This video shows the lookup."),
    ("This isn't a delay, i" + "t's a hold.", "X, not Y", "This is a hold."),
    ("It's not just a tool, it's a shift.", "X, not Y", "It's a tool."),
    ("This doesn't mean every choice is equal. It means no system confirms it.", "X, not Y",
     "No system confirms every choice."),
    ("DOL publishes the outcome, not the reasoning.", "X, not Y", "DOL publishes the outcome. It doesn't publish the reasoning."),
    ("We read the file, we fix the bug, we run the tests, and we ship the build at night.", "comma chain",
     "We read the file and fix the bug. Then we ship."),
]


@pytest.mark.parametrize("text,needle,control", HARD, ids=[h[1] for h in HARD])
def test_hard_rule_fires_and_control_passes(text, needle, control):
    assert hits(text, needle), (text, rules(text))
    assert not hits(control, needle), (control, rules(control))


# ---------------------------------------------------------------- false flags that must stay fixed

def test_test_harness_is_not_filler():
    assert not hits("The test har" + "ness runs every case.", "filler")
    assert hits("We har" + "ness the data.", "filler")


def test_clause_final_verb_is_not_uncontracted():
    assert not hits("Tell me what it is.", "it's")
    assert not hits("Leave them as they are, then save.", "they're")
    assert not hits("Nothing here is legal advice.", "here's")


def test_legal_mode_skips_contractions_only():
    assert not hits("You do not need to file.", "don't", legal=True)
    assert hits(f"You do not need to file {EM} ever.", "em-dash", legal=True)


def test_hard_only_drops_soft_rules():
    text = "Additionally, the data is comprehensive."
    assert any(level == "soft" for level, _ in vc.scan_text(text))
    assert all(level == "hard" for level, _ in vc.scan_text(text, hard_only=True))


def test_a_list_of_short_items_is_not_a_comma_chain():
    assert not hits("Look up PERM, H-1B, H-2A, H-2B and CW-1 cases.", "comma chain")
    assert not hits("Our office: 12 Example Row, Ste 300, Springfield, IL 62701.", "comma chain")


def test_this_page_is_pointing_on_the_web_and_narration_in_a_deck():
    assert not hits("This page lists every employer.", "narrates")
    assert hits("This page lists every employer.", "narrates", docs=True)


def test_congrats_bang_is_allowed():
    assert not hits(f"Congrats{BANG}", "exclamation")


# ---------------------------------------------------------------- soft rules

SOFT = [
    ("Addition" + "ally, the file loads.", "AI word", "The file loads too."),
    ("We navi" + "gate the eco" + "system together.", "clustered", "We read the data together."),
    ("Great ques" + "tion, here's the answer.", "AI phrase", "Here's the answer."),
    ("Honestly? It works.", "AI phrase", "It works."),
    ("No fees, no forms, and no waiting.", "negation chain", "There are no fees."),
    ("Is it free? Yes.", "self-answered", "It's free."),
    ("The file loads; the page renders.", "semicolon", "The file loads. The page renders."),
    ("What matters is the date.", "Wh- clause", "The date matters."),
    ("What is PERM?", "what's", "PERM is a labor certification."),
    ("The case moved → DOL decided.", "arrow", "The case moved, and DOL decided."),
    ("See [your name here] in the form.", "placeholder", "See the name in the form."),
    ("The queue grew this week by a lot. The queue shrank last week by a bit. The queue held the week before that too.",
     "start with", "The queue grew. It shrank last week, slowly at first, then all at once after the holiday."),
    ("It moved. It stopped. It moved.", "very short", "It moved, then stopped for two weeks before it moved again."),
    ("The first sentence has exactly eight words here. The second sentence has exactly eight words too. "
     "Each third sentence also has eight words there.", "same length",
     "Short one. The second sentence runs a good deal longer than the first one does."),
]


@pytest.mark.parametrize("text,needle,control", SOFT, ids=[s[1] for s in SOFT])
def test_soft_rule_fires_and_control_passes(text, needle, control):
    assert hits(text, needle), (text, rules(text))
    assert not hits(control, needle), (control, rules(control))


def test_curly_quotes_only_in_plain_text():
    assert hits("He said “fine”.", "curly quote", plain=True)
    assert not hits("He said “fine”.", "curly quote")


# ---------------------------------------------------------------- files

def run(tmp_path, name, body, *args):
    p = tmp_path / name
    p.write_text(body, encoding="utf-8")
    res = subprocess.run([sys.executable, PATH, *args, str(p)], capture_output=True, text=True)
    return res


def test_markdown_skips_code_quotes_and_keeps_frontmatter(tmp_path):
    body = ("---\ntitle: \"A tool that is fast\"\nslug: x\n---\n\n"
            "```\nit is code\n```\n\n> It is a quote from DOL.\n\nPlain words here.\n")
    res = run(tmp_path, "a.mdx", body, "--json")
    found = json.loads(res.stdout)
    assert [f["where"] for f in found] == ["line 2"], found  # only the title's "that is"... reads "is fast"
    assert res.returncode == 1


def test_markdown_clean_file_passes(tmp_path):
    res = run(tmp_path, "a.md", "# Heading\n\nIt's plain and short.\n")
    assert res.returncode == 0, res.stdout
    assert "PASS" in res.stdout


def test_markdown_list_items_are_separate_blocks(tmp_path):
    body = "- The first item has eight words in it.\n- The second item has eight words in it.\n- The third item has eight words in it.\n"
    res = run(tmp_path, "a.md", body, "--json")
    assert not any("same length" in f["rule"] for f in json.loads(res.stdout or "[]"))


def test_markdown_format_rules(tmp_path):
    res = run(tmp_path, "a.md", "## Overview\n\n- **Fast.** It loads.\n", "--json")
    rules_found = {f["rule"] for f in json.loads(res.stdout)}
    assert any("generic heading" in r for r in rules_found)
    assert any("period after a bold" in r for r in rules_found)


def test_tsx_reads_jsx_text_and_prose_strings_only(tmp_path):
    body = (
        'import x from "./it is a path";\n'
        "// it is a comment\n"
        'export function A() {\n'
        '  const cls = "flex items-center gap-2 text-sm";\n'
        '  return <p className="mt-2">It is <strong>ready</strong> for you.{" "}<a href="/x">Read more</a></p>;\n'
        "}\n"
        'export const msg = "This is not a test of anything at all.";\n'
    )
    res = run(tmp_path, "a.tsx", body, "--json")
    if "typescript not found" in res.stderr:
        pytest.skip("needs the typescript package: set VOICE_CHECK_TS")
    found = json.loads(res.stdout)
    lines = sorted({f["where"] for f in found})
    assert lines == ["line 5", "line 7"], found
    assert any("It is ready for you" in f["text"] for f in found)


def test_json_and_python_and_html(tmp_path):
    res = run(tmp_path, "a.json", json.dumps({"card": {"title": "It is a card about the queue"}}), "--json")
    assert json.loads(res.stdout)[0]["where"].endswith("$.card.title")
    res = run(tmp_path, "a.py", '"""It is a docstring."""\nMSG = "It is a message for the owner."\n', "--json")
    assert [f["where"] for f in json.loads(res.stdout)] == ["line 2"]
    res = run(tmp_path, "a.html", "<html><style>p{}</style><body><p>It is busy right now.</p></body></html>", "--json")
    assert json.loads(res.stdout)[0]["text"] == "It is busy right now."


def test_folder_walk_skips_tests_and_node_modules(tmp_path):
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "a.md").write_text("It is here.")
    (tmp_path / "a.test.ts").write_text('const s = "It is a test string here.";')
    (tmp_path / "b.md").write_text("It's fine.")
    res = subprocess.run([sys.executable, PATH, str(tmp_path)], capture_output=True, text=True)
    assert res.returncode == 0, res.stdout


def test_exit_codes(tmp_path):
    assert run(tmp_path, "a.txt", "It is bad.").returncode == 1
    assert run(tmp_path, "b.txt", "It's fine.").returncode == 0
    assert subprocess.run([sys.executable, PATH], capture_output=True).returncode == 2
