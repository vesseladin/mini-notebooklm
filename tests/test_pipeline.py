"""Offline tests: no API key and no network needed. Run: python -m unittest discover -s tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import llm_client  # noqa: E402
from app import friendly_error, run_pipeline  # noqa: E402
from llm_client import LLMCallError  # noqa: E402
from output_validator import OutputFormatError, parse_and_validate  # noqa: E402
from retriever import rank_sections, select_context  # noqa: E402
from source_loader import SourceEmptyError, SourceMissingError, load_source, split_sections  # noqa: E402

SAMPLE = ROOT / "tests" / "fixtures" / "sample_handbook.md"


class LoaderTests(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(SourceMissingError):
            load_source(ROOT / "data" / "nope.md")

    def test_empty_file(self):
        with self.assertRaises(SourceEmptyError):
            load_source(ROOT / "data" / "bad_samples" / "empty.txt")

    def test_sections_have_ids_and_titles(self):
        sections = split_sections(load_source(SAMPLE))
        self.assertGreaterEqual(len(sections), 8)
        self.assertEqual(sections[0].id, "S01")
        self.assertIn("Vacation", [s.title for s in sections])


FAKE_PAGE = """<html><head><title>Fake FAQ</title><script>var x = 1;</script></head><body>
<header><a>Menu item</a></header>
<div><ul><li>English</li><li>German</li></ul><p>Chat 000-000</p></div>
<h1>How does boarding work?</h1>
<p>Boarding follows a simple flow at the terminal, and your time is on the pass.</p>
<p><b>At the terminal</b></p>
<ul><li><p>Show your passport and boarding pass at the desk.</p></li></ul>
<p><b>Luggage</b></p>
<ul><li><p>Bags arrive in the cabin later in the afternoon.<br>Keep valuables with you.</p></li></ul>
<footer><a>Terms</a> Careers</footer></body></html>"""


class HtmlLoaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        path = Path(self.tmp.name) / "page.html"
        path.write_text(FAKE_PAGE, encoding="utf-8")
        self.text = load_source(path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_page_chrome_is_removed(self):
        for junk in ["Menu item", "English", "Chat 000-000", "Careers", "var x"]:
            self.assertNotIn(junk, self.text)

    def test_headings_become_section_titles(self):
        sections = split_sections(self.text)
        self.assertEqual([s.title for s in sections],
                         ["How does boarding work?", "At the terminal", "Luggage"])
        self.assertIn("later in the afternoon", sections[2].text)


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.text = load_source(SAMPLE)
        self.sections = split_sections(self.text)

    def test_vacation_question_ranks_vacation_first(self):
        top = rank_sections("How many vacation days do I get?", self.sections)[0][0]
        self.assertEqual(top.title, "Vacation")

    def test_auto_uses_direct_for_small_source(self):
        sel = select_context("anything", self.sections, self.text)
        self.assertEqual(sel.method, "direct")

    def test_synonyms_and_plurals_match(self):
        from retriever import tokenize
        self.assertEqual(tokenize("suitcases"), tokenize("luggage"))
        self.assertEqual(tokenize("bags"), tokenize("Baggage"))
        self.assertEqual(tokenize("class"), ["class"])

    def test_suitcase_question_finds_luggage_delivery_section(self):
        guide = ROOT / "data" / "lovebyte_guest_guide.md"
        text = load_source(guide)
        sections = split_sections(text)
        question = "I've checked my suitcase at the terminal. Will it be in my cabin at 1pm?"
        top = [s.title for s, _ in rank_sections(question, sections)[:4]]
        self.assertIn("7. When your luggage reaches the cabin", top)

    def test_retrieval_with_no_match_returns_nothing(self):
        sel = select_context("zebra xylophone", self.sections, self.text, mode="retrieval")
        self.assertEqual(sel.sections, [])


class QuoteMarkdownTests(unittest.TestCase):
    def setUp(self):
        from source_loader import Section
        self.sections = [Section("S01", "Food", "**Beanline Coffee Bar (Deck 4)** opens at 10:00 a.m. on boarding day.")]

    def _reply(self, quote):
        return ('{"answerable": true, "answer": "x", "citations": '
                f'[{{"section_id": "S01", "quote": "{quote}"}}], "not_covered": ""}}')

    def test_quote_without_bold_marks_is_accepted(self):
        data = parse_and_validate(self._reply("Beanline Coffee Bar (Deck 4) opens at 10:00 a.m."), self.sections)
        self.assertTrue(data["answerable"])

    def test_invented_quote_is_still_rejected(self):
        with self.assertRaises(OutputFormatError):
            parse_and_validate(self._reply("Beanline Coffee Bar closes at 6:00 p.m."), self.sections)

    def test_wrong_section_label_is_corrected_when_the_quote_is_in_exactly_one_section(self):
        from source_loader import Section
        sections = [Section("S12", "11. Timeline", "Porters begin at 10:30 a.m."),
                    Section("S13", "12. Eating", "Lemonade stations are on Decks 9 and 10.")]
        for wrong in ("S12", "S99"):
            reply = json.dumps({"answerable": True, "answer": "x", "not_covered": "",
                                "citations": [{"section_id": wrong, "quote": "Lemonade stations are on Decks 9 and 10."}]})
            result = parse_and_validate(reply, sections)
            self.assertEqual(result["citations"][0]["section_id"], "S13")

    def test_wrong_label_is_still_rejected_when_the_quote_is_nowhere_or_in_two_sections(self):
        from source_loader import Section
        sections = [Section("S12", "A", "Both sections say this exact sentence."),
                    Section("S13", "B", "Both sections say this exact sentence.")]
        for quote, wrong in (("A sentence that is in no section at all.", "S12"),
                             ("Both sections say this exact sentence.", "S99")):
            reply = json.dumps({"answerable": True, "answer": "x", "not_covered": "",
                                "citations": [{"section_id": wrong, "quote": quote}]})
            with self.assertRaises(OutputFormatError):
                parse_and_validate(reply, sections)

    def test_single_and_double_quote_marks_inside_a_quote_are_the_same(self):
        from source_loader import Section
        sections = [Section("S01", "T", 'Twice a week we have a "smart evening", which means collared shirts or dresses.')]
        quote = "Twice a week we have a 'smart evening', which means collared shirts or dresses."
        self.assertTrue(parse_and_validate(self._reply(quote), sections)["answerable"])

    def test_changed_words_inside_quote_marks_are_still_rejected(self):
        from source_loader import Section
        sections = [Section("S01", "T", 'Twice a week we have a "smart evening", which means collared shirts or dresses.')]
        with self.assertRaises(OutputFormatError):
            parse_and_validate(self._reply("Twice a week we have a 'formal evening', which means collared shirts or dresses."), sections)

    def test_quote_that_flattens_a_bullet_list_is_accepted(self):
        from source_loader import Section
        text = "Bring these with you:\n\n- Your passport, and any visa.\n- Your boarding pass.\n\n1. Hand your bags to a porter.\n2. Collect a receipt."
        sections = [Section("S01", "T", text)]
        for quote in ("Bring these with you: Your passport, and any visa. Your boarding pass.",
                      "Hand your bags to a porter. Collect a receipt."):
            self.assertTrue(parse_and_validate(self._reply(quote), sections)["answerable"])

    def test_flattened_list_with_an_invented_item_is_rejected(self):
        from source_loader import Section
        sections = [Section("S01", "T", "Bring these with you:\n\n- Your passport.\n- Your boarding pass.")]
        with self.assertRaises(OutputFormatError):
            parse_and_validate(self._reply("Bring these with you: Your passport. Your vaccination card."), sections)

    def test_quote_ending_with_a_period_mid_sentence_is_accepted(self):
        from source_loader import Section
        sections = [Section("S01", "T", "It opens at 11:30 a.m. on boarding day and is included in your fare.")]
        self.assertTrue(parse_and_validate(self._reply("opens at 11:30 a.m. on boarding day."), sections)["answerable"])

    def test_ellipsis_joins_real_parts_in_order(self):
        quote = "Beanline Coffee Bar (Deck 4)... opens at 10:00 a.m. on boarding day."
        self.assertTrue(parse_and_validate(self._reply(quote), self.sections)["answerable"])

    def test_ellipsis_with_wrong_order_or_invented_part_is_rejected(self):
        for quote in ("opens at 10:00 a.m. on boarding day... Beanline Coffee Bar (Deck 4)",
                      "Beanline Coffee Bar (Deck 4)... closes at 6:00 p.m. today"):
            with self.assertRaises(OutputFormatError):
                parse_and_validate(self._reply(quote), self.sections)

    def test_ellipsis_with_tiny_part_is_rejected(self):
        with self.assertRaises(OutputFormatError):
            parse_and_validate(self._reply("Beanline... a.m."), self.sections)


class RetrievalCheckScriptTests(unittest.TestCase):
    def setUp(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("check_retrieval", ROOT / "eval" / "check_retrieval.py")
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.sections = split_sections(load_source(ROOT / "data" / "lovebyte_guest_guide.md"))

    def test_statuses(self):
        cases = [
            {"id": "a", "question": "Can I bring beer on board?", "expected": ["10"], "note": ""},
            {"id": "b", "question": "Can I bring beer on board?", "expected": ["10", "S99"], "note": ""},
            {"id": "c", "question": "zebra xylophone", "expected": ["10"], "note": ""},
            {"id": "d", "question": "Can I smoke on the balcony?", "expected": [], "note": ""},
        ]
        statuses = [r["status"] for r in self.mod.evaluate(cases, self.sections, k=5)]
        self.assertEqual(statuses, ["PASS", "PART", "MISS", "INFO"])

    def test_case_file_loads_and_runs(self):
        cases = self.mod.load_cases(ROOT / "eval" / "retrieval_cases.csv")
        self.assertGreaterEqual(len(cases), 5)
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            code = self.mod.main(["--strict"])
        self.assertEqual(code, 0)


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.sections = split_sections(load_source(SAMPLE))

    def test_valid_output(self):
        raw = ('{"answerable": true, "answer": "25 days.", "citations": '
               '[{"section_id": "S04", "quote": "25 vacation days per calendar year"}], "not_covered": ""}')
        self.assertTrue(parse_and_validate(raw, self.sections)["answerable"])

    def test_not_json(self):
        with self.assertRaises(OutputFormatError):
            parse_and_validate("hello", self.sections)

    def test_invented_quote_is_rejected(self):
        raw = ('{"answerable": true, "answer": "30 days.", "citations": '
               '[{"section_id": "S04", "quote": "30 vacation days"}], "not_covered": ""}')
        with self.assertRaises(OutputFormatError):
            parse_and_validate(raw, self.sections)

    def test_missing_key(self):
        with self.assertRaises(OutputFormatError):
            parse_and_validate('{"answer": "x"}', self.sections)


class PipelineTests(unittest.TestCase):
    def _run(self, question, llm, source=SAMPLE):
        out = tempfile.mkdtemp()
        import output_writer
        original = output_writer.OUTPUT_DIR
        output_writer.OUTPUT_DIR = Path(out)
        try:
            # write_output takes output_dir default at import time, so patch via a wrapper
            import app
            app.write_output = lambda q, s, sel, r, output_dir=Path(out): output_writer.write_output(q, s, sel, r, output_dir)
            return run_pipeline(source, question, llm=llm, log=lambda *_: None)
        finally:
            output_writer.OUTPUT_DIR = original

    def test_end_to_end_with_mock(self):
        result, selection, path = self._run("How many vacation days do I get?", llm_client.call_mock)
        self.assertTrue(path.exists())
        self.assertTrue(result["citations"])

    def test_llm_failure_has_friendly_message(self):
        with self.assertRaises(LLMCallError) as ctx:
            self._run("question", llm_client.call_mock_failure)
        self.assertIn("[LLM call failed]", friendly_error(ctx.exception))

    def test_bad_format_has_friendly_message(self):
        with self.assertRaises(OutputFormatError) as ctx:
            self._run("question", llm_client.call_mock_bad_format)
        self.assertIn("[output format mismatch]", friendly_error(ctx.exception))

    def test_one_retry_recovers_from_an_invented_quote(self):
        import json
        calls = []

        def flaky(messages):
            calls.append(messages)
            if len(calls) == 1:
                return json.dumps({"answerable": True, "answer": "x", "not_covered": "",
                                   "citations": [{"section_id": "S01", "quote": "words that are not in the source"}]})
            return llm_client.call_mock(calls[0])

        result, _, path = self._run("How many vacation days do I get?", flaky)
        self.assertEqual(len(calls), 2)
        self.assertIn("rejected", calls[1][-1]["content"])
        self.assertTrue(path.exists())

    def test_two_bad_replies_still_raise_after_exactly_one_retry(self):
        calls = []

        def always_bad(messages):
            calls.append(messages)
            return llm_client.call_mock_bad_format(messages)

        with self.assertRaises(OutputFormatError):
            self._run("question", always_bad)
        self.assertEqual(len(calls), 2)

    def test_llm_failure_is_not_retried(self):
        calls = []

        def down(messages):
            calls.append(messages)
            return llm_client.call_mock_failure(messages)

        with self.assertRaises(LLMCallError):
            self._run("question", down)
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
