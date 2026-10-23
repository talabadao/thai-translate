"""Tests for retrieval cards: tools/build_cards.py, skills/thai-writing/scripts/thai_index.py and the
card parts of the hooks in thai_native.py (docs/research/08-retrieval-indexing.md §8).

Run: python3 -m unittest discover -s tests -v
"""
import io
import json
import os
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "thai-writing" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))

import thai_native as tn  # noqa: E402
import thai_index as ti  # noqa: E402
import build_cards  # noqa: E402
from card_src import specs  # noqa: E402

TASKS = {t["id"]: t["prompt"] for name in ("tasks.json", "tasks-terms.json")
         for t in json.loads((ROOT / "bench" / name).read_text(encoding="utf-8"))["tasks"]}

SOURCE_PROMPT = ("แปลส่วนนี้ของ README เป็นภาษาไทยสำหรับ dev ในทีม: 'Before running the tests, make sure you have "
                 "Java 17 installed. The suite is executed by Maestro, which needs a running emulator. It is recommended "
                 "that you use the provided script, as it will automatically boot an emulator with the correct configuration.'")


def run_cli(argv, stdin_text=None, env=None):
    old_env = dict(os.environ)
    old_stdin = sys.stdin
    if env:
        os.environ.update(env)
    if stdin_text is not None:
        sys.stdin = io.StringIO(stdin_text)
    out, err = io.StringIO(), io.StringIO()
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = tn.main(argv)
    finally:
        sys.stdin = old_stdin
        os.environ.clear()
        os.environ.update(old_env)
    return code, out.getvalue(), err.getvalue()


def hook_prompt(prompt, session="s1", env=None):
    code, out, _ = run_cli(["hook", "prompt"], json.dumps({"prompt": prompt, "session_id": session}), env)
    assert code == 0
    return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else ""


class Isolated(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = {k: os.environ.get(k) for k in ("THAI_NATIVE_HOME", "CLAUDE_PLUGIN_DATA")}
        os.environ["THAI_NATIVE_HOME"] = self.tmp.name
        os.environ.pop("CLAUDE_PLUGIN_DATA", None)
        self.old_cwd = os.getcwd()
        os.chdir(self.tmp.name)
        for k in list(os.environ):
            if k.startswith("CLAUDE_PLUGIN_OPTION_") or (k.startswith("THAI_NATIVE_") and k != "THAI_NATIVE_HOME"):
                del os.environ[k]
        tn._PLUGIN_OPTIONS = {}

    def tearDown(self):
        os.chdir(self.old_cwd)
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()


class CardBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards, cls.errors = build_cards.build()

    def test_build_has_no_errors(self):
        self.assertEqual(self.errors, [])

    def test_cards_jsonl_is_fresh(self):
        shipped = build_cards.OUT.read_text(encoding="utf-8")
        self.assertEqual(shipped, build_cards.serialize(self.cards),
                         "cards.jsonl is stale: run python3 tools/build_cards.py")

    def test_ids_unique_kinds_and_token_limits(self):
        ids = [c["id"].lower() for c in self.cards]
        self.assertEqual(len(ids), len(set(ids)))
        kinds = {c["kind"] for c in self.cards}
        self.assertEqual(kinds, set(ti.KINDS))
        for c in self.cards:
            self.assertLessEqual(c["tokens"], ti.CARD_LIMITS[c["kind"]], c["id"])

    def test_core_card_per_genre_file_and_translation(self):
        cores = {c["id"] for c in self.cards if c["kind"] == "core"}
        self.assertEqual(cores, {g + ".core" for g in build_cards.GENRE_FILES} | {"translate.core"})

    def test_lint_cards_match_patterns_json(self):
        rules = json.loads(build_cards.PATTERNS_JSON.read_text(encoding="utf-8"))["rules"]
        rule_ids = {r["id"] for r in rules}
        lint_ids = {c["id"] for c in self.cards if c["kind"] == "lint"}
        self.assertEqual(lint_ids, rule_ids)
        for c in self.cards:
            for lid in c.get("lint") or []:
                self.assertIn(lid, rule_ids, c["id"])

    def test_triggers_fire_on_hit_examples_only(self):
        import re
        for spec in specs.PATTERNS + specs.REGISTER:
            rx = re.compile(spec["trigger"], re.I | re.M)
            self.assertTrue(spec["hit"] and spec["miss"], spec["id"])
            for s in spec["hit"]:
                self.assertTrue(rx.search(s), "%s misses %r" % (spec["id"], s))
            for s in spec["miss"]:
                self.assertFalse(rx.search(s), "%s fires on %r" % (spec["id"], s))

    def test_compact_drops_bad_lines_and_reasons(self):
        text = "## กฎ\n1. ใช้ bullet ได้ เพราะอ่านง่าย\n<example>\nป้าย\n> ✅ ดี\n❌ แย่\n</example>"
        out = build_cards.compact(text, brief=True)
        self.assertNotIn("❌", out)
        self.assertNotIn("เพราะ", out)
        self.assertIn("ตัวอย่าง: ป้าย", out)
        self.assertIn("✅ ดี", out)

    def test_references_still_have_no_stray_anchor(self):
        for path in (ROOT / "skills" / "thai-writing" / "references").rglob("*.md"):
            errors = []
            build_cards.parse_anchors(path, errors)
            self.assertEqual(errors, [], str(path))


class LookupTests(Isolated):
    def test_id_lookup_is_case_insensitive(self):
        self.assertEqual(ti.card_by_id("tr09")["id"], "TR09")
        self.assertEqual(ti.card_by_id("JIRA.CORE")["kind"], "core")
        self.assertIsNone(ti.card_by_id("nope.core"))

    def test_unknown_id_suggests_nearest(self):
        self.assertIn("jira.core", ti.nearest_ids("jira.cor"))
        code, out, err = run_cli(["card", "jira.cor"])
        self.assertEqual(code, 1)
        self.assertIn("jira.core", err)

    def test_card_cli_shows_full_card(self):
        code, out, _ = run_cli(["card", "tr.which", "TR07"])
        self.assertEqual(code, 0)
        self.assertIn("The token expired, which logged everyone out.", out)  # src_en in full view
        self.assertIn("❌", out)
        self.assertIn("✅ ผู้ใช้เลือกได้เอง", out)

    def search_ids(self, q, **kw):
        return [c["id"] for c in ti.search(q, **kw)]

    def test_search_thai_and_english(self):
        self.assertIn("TR09", self.search_ids("ซึ่ง ซ้อน", k=3))
        self.assertIn("TR01", self.search_ids("ถูก โดย", k=2))
        self.assertEqual(self.search_ids("make sure", k=3)[0], "tr.make-sure")
        self.assertIn("tr.passive-by", self.search_ids("passive", k=3))
        self.assertEqual(self.search_ids("TR09")[0], "TR09")

    def test_search_filters(self):
        self.assertEqual(self.search_ids("ขอโทษ", kind="register", k=1), ["reg.bad-news"])
        for c in ti.search("ข้อความ", genre="slack", k=5):
            self.assertIn("chat", c.get("genre") or [])

    def test_search_cli_json(self):
        code, out, _ = run_cli(["search", "which", "--kind", "pattern", "--json", "--k", "2"])
        self.assertEqual(json.loads(out)[0]["id"], "tr.which")

    def test_examples_cli(self):
        code, out, _ = run_cli(["examples", "--genre", "slack", "--k", "1"])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("ex.chat."))
        code, _, err = run_cli(["examples", "--genre", "poetry"])
        self.assertEqual(code, 1)

    def test_prep_budget_and_content(self):
        src = Path(self.tmp.name) / "src.md"
        src.write_text(ti.english_source(SOURCE_PROMPT), encoding="utf-8")
        code, out, _ = run_cli(["prep", "--file", str(src)])
        self.assertEqual(code, 0)
        self.assertIn("translate.core", out)
        self.assertLess(out.index("tr.make-sure"), out.index("tr.which"))  # source order
        self.assertIn("keep English", out)
        self.assertLessEqual(ti.estimate_tokens(out), ti.PREP_MAX_TOKENS)


class RouterTests(unittest.TestCase):
    def test_bench_genres(self):
        cases = {"jira-bug-ticket": ("jira", "jira.core"), "jira-status": ("jira", None),
                 "slides-sprint-review": ("slides", "slides.core"), "email-client-delay": ("email", "email.core"),
                 "pr-review-junior": ("code-review", None), "slack-ask-senior": ("chat", None),
                 "ux-microcopy": ("ux", "ux.core"), "postmortem": ("docs", "docs.core"),
                 "translate-readme": ("translate", "translate.core"),
                 "onboarding-doc": ("docs", "docs.core")}  # JIRA-123 and "commit message" are material
        for tid, (genre, core) in cases.items():
            r = ti.route(TASKS[tid])
            self.assertEqual((r["genre"], r["core"]), (genre, core), tid)

    def test_internal_email_gets_no_core_card(self):
        self.assertIsNone(ti.route("ช่วยเขียนอีเมลภายในทีมนัดประชุม sprint planning วันจันทร์ 10 โมง")["core"])

    def test_more_than_two_genres_no_core(self):
        r = ti.route("ทำสไลด์ อีเมล และ README เรื่องเดียวกัน แล้วโพสต์ใน Slack ด้วย")
        self.assertIsNone(r["core"])

    def test_register_signals(self):
        self.assertEqual(ti.plan_cards(TASKS["email-client-delay"])["register"], "reg.bad-news")
        self.assertEqual(ti.plan_cards(TASKS["slack-ask-senior"])["register"], "reg.senior")
        self.assertEqual(ti.plan_cards(TASKS["email-client-api"])["register"], "reg.external")
        self.assertIsNone(ti.plan_cards(TASKS["jira-status"])["register"])

    def test_translation_patterns_in_source_order(self):
        plan = ti.plan_cards(SOURCE_PROMPT)
        self.assertEqual(plan["genre"], "translate")
        p = plan["patterns"]
        for cid in ("tr.make-sure", "tr.passive-by", "tr.which", "tr.it-is", "tr.ly"):
            self.assertIn(cid, p)
        self.assertLess(p.index("tr.make-sure"), p.index("tr.which"))

    def test_short_source_gets_core_but_no_patterns(self):
        plan = ti.plan_cards("ช่วยแปลเป็นไทย: 'Your session has expired. Please log in again.'")
        self.assertEqual((plan["core"], plan["patterns"]), ("translate.core", []))

    def test_english_source_extraction_keeps_apostrophes(self):
        src = ti.english_source(TASKS["translate-release-notes"])
        self.assertTrue(src.startswith("What's new in 3.5"))
        self.assertTrue(src.endswith("Settings > Help."))

    def test_not_translate_words(self):
        for p in ("คำนี้แปลว่าอะไร", "แปลกดีนะ บั๊กนี้", "แปลงไฟล์ CSV เป็น JSON"):
            self.assertNotEqual(ti.route(p)["genre"], "translate", p)


class PromptHookTests(Isolated):
    def setUp(self):
        super().setUp()
        run_cli(["config", "set", "prompt_cards", "on"])  # default is off since the 0.2.0 A/B

    def test_english_only_prompts_are_silent(self):
        for p in ("Write a Python function that returns the n-th Fibonacci number iteratively.",
                  "Translate this function from JavaScript to TypeScript and add types.",
                  "Draft a Jira ticket description for the login crash on Android 14."):
            self.assertEqual(hook_prompt(p), "", p)

    def test_core_card_once_per_session(self):
        p = TASKS["jira-bug-ticket"]
        first = hook_prompt(p, "a")
        self.assertIn("การ์ด jira.core", first)
        self.assertIn("งานนี้ดูเป็น Jira ticket", first)
        self.assertNotIn("jira.core", hook_prompt(p, "a"))
        self.assertIn("jira.core", hook_prompt(p, "b"))
        state = list((Path(self.tmp.name) / "sessions").glob("*.json"))
        self.assertEqual(len(state), 2)

    def test_compaction_forgets_session(self):
        p = TASKS["slides-proposal"]
        self.assertIn("slides.core", hook_prompt(p, "c"))
        code, out, _ = run_cli(["hook", "session-start"], json.dumps({"session_id": "c", "source": "compact"}))
        self.assertEqual((code, out), (0, ""))
        self.assertIn("slides.core", hook_prompt(p, "c"))

    def test_session_files_pruned_after_7_days(self):
        folder = Path(self.tmp.name) / "sessions"
        folder.mkdir()
        old = folder / "old.json"
        old.write_text("{}", encoding="utf-8")
        past = time.time() - 8 * 24 * 3600
        os.utime(str(old), (past, past))
        hook_prompt(TASKS["slides-proposal"], "d")
        self.assertFalse(old.exists())

    def test_translation_prompt_pushes_pattern_cards(self):
        out = hook_prompt(SOURCE_PROMPT, "e")
        self.assertIn("translate.core", out)
        self.assertIn("- tr.which", out)
        self.assertLess(out.index("tr.make-sure"), out.index("tr.which"))
        self.assertNotIn("❌", out.split("ต้นฉบับอังกฤษ")[1])  # pushed before writing: ✅ only

    def test_register_card(self):
        out = hook_prompt(TASKS["slack-decline-pm"], "f")
        self.assertIn("การ์ด reg.bad-news", out)

    def test_output_budget(self):
        long_source = " ".join(["The release was delayed by QA, which means you must make sure the "
                                "deployment is performed successfully; however, it is important that we provide "
                                "comprehensive tests in order to ensure seamless rollouts."] * 40)
        prompt = "แปลเป็นไทยให้ผู้บริหาร ขอโทษลูกค้าด้วย: '" + long_source + "'"
        out = hook_prompt(prompt, "g")
        self.assertLessEqual(len(out), tn.PROMPT_HOOK_MAX_CHARS)
        self.assertIn("translate.core", out)

    def test_prompt_cards_off_keeps_term_note(self):
        p = TASKS["jira-bug-ticket"]
        run_cli(["config", "set", "prompt_cards", "off"])
        out = hook_prompt(p, "h")
        self.assertIn("thai-native glossary", out)
        self.assertNotIn("การ์ด", out)

    def test_prompt_cards_default_off_and_env_on(self):
        run_cli(["config", "unset", "prompt_cards"])
        out = hook_prompt(TASKS["jira-bug-ticket"], "i")
        self.assertNotIn("jira.core", out)
        self.assertIn("thai-native glossary", out)
        out = hook_prompt(TASKS["jira-bug-ticket"], "i2", env={"THAI_NATIVE_PROMPT_CARDS": "on"})
        self.assertIn("jira.core", out)

    def test_random_control_arm(self):
        out = hook_prompt(TASKS["jira-bug-ticket"], "j", env={"THAI_NATIVE_CARDS_RANDOM": "1"})
        self.assertIn(".core (ย่อจาก", out)
        self.assertNotIn("การ์ด jira.core", out)
        # the real card is what the session remembers, so the timing matches the push arm
        self.assertIn("jira.core", ti.session_seen("j"))


class LintHookTests(Isolated):
    TEXT = ("ระบบนี้ถูกพัฒนาโดยทีมงานของเราเป็นเวลาหลายเดือน แล้วจึงทำการ deploy ขึ้น production ในวันศุกร์ "
            "ผู้ใช้สามารถเลือกได้ และสิ่งนี้จะช่วยให้ build เร็วขึ้น")

    def run_post(self, content):
        payload = {"tool_name": "Write", "tool_input": {"file_path": "notes.md", "content": content}}
        code, out, _ = run_cli(["hook", "post"], json.dumps(payload, ensure_ascii=False))
        return json.loads(out)["hookSpecificOutput"]["additionalContext"]

    def test_lint_hook_appends_up_to_three_cards(self):
        ctx = self.run_post(self.TEXT)
        cards = ctx.split("การ์ดของกฎที่เจอ")[1]
        lines = [ln for ln in cards.splitlines() if ln.startswith("- ")]
        self.assertTrue(1 <= len(lines) <= 3)
        self.assertIn("❌", cards)
        self.assertIn("- TR13 ❌ สิ่งนี้จะช่วยให้ build เร็วขึ้น ✅ วิธีนี้ช่วยให้ build เร็วขึ้น", cards)

    def test_lint_hook_size(self):
        ctx = self.run_post("\n\n".join([self.TEXT] * 60))
        self.assertLessEqual(len(ctx), 10000)
        self.assertLessEqual(ti.estimate_tokens(ctx.split("การ์ดของกฎที่เจอ")[1]), 400)

    def test_lint_card_for_rule_newer_than_cards_jsonl(self):
        card = ti.lint_card_from_rule({"id": "ZZ01", "message": "m", "fix": "f",
                                       "examples": {"bad": ["ทำการ deploy แล้ว"], "good": ["deploy แล้ว"]}})
        self.assertEqual((card["bad"], card["good"]), ("ทำการ deploy แล้ว", "deploy แล้ว"))


class InflectionTests(unittest.TestCase):
    ROWS = [{"term": t, "aliases": a, "policy": "keep_en", "th": "", "translit": "", "avoid": ""}
            for t, a in [("push notification", ""), ("upload", ""), ("blocker", ""), ("check", ""), ("note", "notes"),
                         ("call", ""), ("BE", ""), ("roll back", "rolled back"), ("API", ""), ("commit", "")]]

    def found(self, text):
        return [r["term"] for r in tn.find_terms(text, self.ROWS, include_thai=False)]

    def test_inflected_forms_match(self):
        self.assertEqual(self.found("uploading push notifications, two blockers and checks"),
                         ["upload", "push notification", "blocker", "check"])
        self.assertEqual(self.found("we are rolling back; the APIs were committed"), ["roll back", "API", "commit"])

    def test_query_is_not_stemmed(self):
        self.assertEqual(self.found("not a function called foo"), [])

    def test_two_letter_acronym_needs_capitals(self):
        self.assertEqual(self.found("it will be fine"), [])
        self.assertEqual(self.found("ask the BE team"), ["BE"])

    def test_matcher_has_regex_api(self):
        rx, names = tn._term_regex(self.ROWS)
        self.assertEqual(rx.search("then uploading files").group(0), "uploading")
        self.assertIsNone(rx.search("nothing here"))
        self.assertEqual(rx.sub("_", "upload and check"), "_ and _")
        self.assertEqual(rx.findall("notes, uploads"), ["notes", "uploads"])


if __name__ == "__main__":
    unittest.main()
