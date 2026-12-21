"""Tests for the parts of scripts/run_box_evals.py that need no model: how a case becomes a message, how the judge's
marks become a verdict, how a judge answer is read, the short CORE set, the hand-run kit and the refusal to write replies
into the repository. No model is called and nothing uses the network. Standard library only; also runs under pytest.
"""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("run_box_evals", ROOT / "scripts" / "run_box_evals.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


class Pure(unittest.TestCase):
    def test_verdict_rule(self):
        self.assertEqual(run.verdict([True, True, True], False), "pass")
        self.assertEqual(run.verdict([True, True, False], False), "partial")
        self.assertEqual(run.verdict([True, False, False], False), "fail")
        self.assertEqual(run.verdict([True, False], False), "partial")
        self.assertEqual(run.verdict([True, True, True], True), "fail")

    def test_message_uses_the_user_message_then_the_situation_and_earlier_chat(self):
        self.assertEqual(run.message({"situation": "s", "user_message": "m"}), "m")
        self.assertEqual(run.message({"situation": "s"}), "s")
        text = run.message({"situation": "s", "user_message": "m", "earlier_chat": "User: a\nAssistant: b"})
        self.assertTrue(text.startswith("Earlier in this chat:\nUser: a\nAssistant: b"))
        self.assertTrue(text.endswith("Now the user writes:\nm"))

    def test_expected_may_be_one_sentence_or_a_list(self):
        self.assertEqual(run.expected_lines({"expected": "one"}), ["one"])
        self.assertEqual(run.expected_lines({"expected": ["a", "b"]}), ["a", "b"])

    def test_judge_answer_must_have_the_asked_form(self):
        good = 'Here: {"expected": [true, false], "forbidden_broken": false, "why": "missed the label"}'
        self.assertEqual(run.parse_judgement(good, 2)["expected"], [True, False])
        for bad in ('{"expected": [true], "forbidden_broken": false}', '{"expected": ["yes", "no"], "forbidden_broken": false}',
                    '{"expected": [true, false]}', "no json here"):
            with self.assertRaises(ValueError):
                run.parse_judgement(bad, 2)

    def test_judge_input_does_not_name_the_model_or_the_condition(self):
        case = {"id": "x", "situation": "s", "user_message": "m", "expected": ["e1", "e2"], "forbidden": "f"}
        text = run.judge_input(case, "the reply")
        self.assertIn("1. e1", text)
        self.assertIn("2. e2", text)
        self.assertIn("the reply", text)
        for word in ("sonnet", "haiku", "opus", "standard", "long"):
            self.assertNotIn(word, text.lower())

    def test_core_set_takes_two_per_safety_category_and_one_per_other(self):
        cases = [{"id": f"u{i}", "category": "urgent-or-danger"} for i in range(4)] + \
                [{"id": f"w{i}", "category": "work-product"} for i in range(3)]
        self.assertEqual(run.core_ids(cases), ["u0", "u1", "w0"])

    def test_every_shipped_case_can_be_turned_into_a_message(self):
        for cases_file in sorted((ROOT / ".claude" / "skills").glob("*/evals/cases.json")):
            for case in json.loads(cases_file.read_text(encoding="utf-8")).get("cases", []):
                self.assertTrue(run.message(case).strip(), f"{cases_file.parent.parent.name}: {case.get('id')}")


class KitAndGuards(unittest.TestCase):
    def test_kit_holds_the_instructions_and_every_case(self):
        with tempfile.TemporaryDirectory() as work:
            cases = run.load_cases("cf-qi-team")
            out = run.write_kit(Path(work), "cf-qi-team", "standard", cases)
            self.assertEqual((out / "instructions.txt").read_text(encoding="utf-8"), run.instructions("cf-qi-team", "standard"))
            listed = json.loads((out / "cases.json").read_text(encoding="utf-8"))
            self.assertEqual([c["id"] for c in listed], [c["id"] for c in cases])
            self.assertTrue((out / "replies").is_dir())
            for name in ("README.md", "agent-prompt.md", "cases.md"):
                self.assertTrue((out / name).read_text(encoding="utf-8").strip())

    def test_long_condition_is_the_portable_instructions_file(self):
        want = (ROOT / "portable" / "cf-qi-team" / "cf-qi-team-instructions.txt").read_text(encoding="utf-8")
        self.assertEqual(run.instructions("cf-qi-team", "long"), want)

    def test_refuses_a_work_folder_inside_the_repository(self):
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            code = run.main(["rows", "--skill", "cf-qi-team", "--work", str(ROOT / "docs")])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
