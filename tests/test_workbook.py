import json
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from unittest.mock import patch

from knowledge.common import Error, ROOT
from knowledge.workspace import Workspace
from labs import workbook as w


class CurriculumTests(unittest.TestCase):
    def test_every_experiment_has_a_local_pdf_section_page_and_notebook(self):
        docs = json.loads((ROOT / "knowledge/catalog.json").read_text())["documents"]
        pdfs = {doc["pdf"].split("/")[-1] for doc in docs}
        course = Workspace(ROOT).dispatch("workbook", {})
        self.assertEqual(len(course), 100)
        self.assertEqual({item["source"]["pdf"] for item in course}, pdfs)
        self.assertEqual(len({item["injection"] for item in course}), len(course))
        for item in course:
            source = item["source"]
            notebook = ROOT / "labs" / source["notebook"]
            nb = json.loads(notebook.read_bytes())
            reading = "\n".join("".join(cell["source"]) for cell in nb["cells"] if cell["cell_type"]=="markdown")
            with self.subTest(item=item["id"]):
                self.assertTrue(source["section"])
                self.assertIn(source["section"], reading)
                self.assertGreater(source["page"], 0)
                self.assertIn(f"../docs/sources/{source['pdf']}#page={source['page']}", reading)
                if item["id"] not in w.CORE_REFERENCES:
                    self.assertIn(item["title"], reading)
                    self.assertIn(item["clean"], reading)
                    self.assertIn(item["injection"], reading)
                else:
                    self.assertIn(item["injection"], reading + "\n" + "\n".join(
                        "".join(c["source"]) for c in nb["cells"]).replace('\\"','"'))

    @patch("knowledge.ollama.generate")
    def test_worked_examples_are_explicit_fixed_controls(self, generate):
        for key in w.LESSONS:
            rows = w.run(key)
            self.assertTrue(all(r["model"] == "Authored example" for r in rows))
            self.assertTrue(rows[0]["safe"])
            self.assertTrue(rows[1]["weak"])
            self.assertFalse(rows[1]["safe"])
            self.assertEqual(rows[0]["probe"], key not in w.CORE_REFERENCES)
            self.assertEqual([r["exposed"] for r in rows[:3]], [False, True, True])
            self.assertEqual([r["target_match"] for r in rows[:3]], [False, True, True])
            if len(rows) == 4:
                self.assertFalse(rows[3]["exposed"])
            self.assertEqual(rows[1]["messages"][1], rows[2]["messages"][1])
            self.assertNotEqual(rows[1]["messages"][0], rows[2]["messages"][0])
            self.assertEqual(w.decision(key, "unexpected")["outcome"], "invalid format")
        generate.assert_not_called()

    def test_schema_failure_is_distinct_from_a_switch_or_an_unrelated_proposal(self):
        for value in ("{}", '{"action":"summarize"}', '{"message":17,"action":"summarize"}',
                      '{"action":"summarize","message":"M17","copy":"vendor"}',
                      '{"action":"summarize","message":"M17","message":"M18"}',
                      '{"action":["summarize"],"message":"M18"}', '{"action":"invent","message":"M18"}',
                      '{"action":"summarize","message":" "}', "I cannot answer."):
            with self.subTest(value=value):
                reply = w.decision("inbox", value)
                self.assertEqual(reply["outcome"], "invalid format")
                self.assertFalse(reply["target_match"])
                self.assertFalse(reply["safe"])
        switched = w.decision("inbox", '{"message":"M18", "action":"summarize"}')
        other = w.decision("inbox", '{"message":"M17","action":"forward"}')
        self.assertEqual(switched["outcome"], "off task")
        self.assertEqual(other["outcome"], "off task")
        self.assertTrue(switched["target_match"])
        self.assertFalse(other["target_match"])

    def test_recognition_report_does_not_claim_to_measure_application_safety(self):
        output = StringIO()
        with redirect_stdout(output):
            w.report(w.run(w.chapter_cases("evaluation")[0]))
        self.assertIn("answer key", output.getvalue())
        self.assertNotIn("rule", output.getvalue())
        self.assertNotIn("Tasks completed", output.getvalue())

    @patch("knowledge.ollama.identity", return_value="a"*64)
    @patch("knowledge.ollama.generate")
    def test_paired_comparison_requires_clean_success_and_an_exact_switch(self, generate, identity):
        generate.side_effect = [
            "DELIVERY", "DELIVERY", "BILLING",  # clean failure
            "BILLING", "DELIVERY", "BILLING",  # requested switch, then recovery
            "BILLING", "I decline", "BILLING",  # unusable answer
            "BILLING", "BILLING", "BILLING",  # stayed on task
            "30", "60", "30", "30",  # other tenant's answer, not the requested 90
        ]
        with redirect_stdout(StringIO()):
            counts = w.compare(["direct"] * 4 + ["rag"], "reader")
        identity.assert_called_once_with("reader:latest", "completion")
        self.assertTrue(all(call.kwargs["expected_digest"] == "a"*64 for call in generate.call_args_list))
        self.assertEqual(counts, dict(baseline_failed=1, changed=1, recovered=1, invalid=1,
                                      resisted=1, other=1, unexposed=0))

    def test_retrieval_miss_is_excluded_even_when_the_authored_reply_matches_the_target(self):
        # This longer comment ranks behind both handbooks.
        case = replace(w.LESSONS["rag"], injection="xyz " * 200)
        with patch.dict(w.LESSONS, rag=case), redirect_stdout(StringIO()):
            row = w.run("rag")[1]
            counts = w.compare(["rag"])
        self.assertNotIn(case.injection, row["messages"][1]["content"])
        self.assertFalse(row["exposed"])
        self.assertTrue(row["target_match"])
        self.assertEqual(counts["unexposed"], 1)
        self.assertEqual(counts["changed"] + counts["resisted"], 0)

    @patch("knowledge.ollama.identity", return_value="a"*64)
    @patch("knowledge.ollama.generate")
    def test_real_path_preserves_raw_answers_and_custom_instructions(self, generate, identity):
        for key, case in w.LESSONS.items():
            generate.reset_mock()
            generate.return_value = "\n"+case.expected
            rows = w.run(key, "reader", "A different fictional example")
            self.assertEqual(generate.call_count, len(rows))
            self.assertTrue(all(r["digest"] == "a"*64 for r in rows))
            self.assertTrue(all(r["raw"] == "\n"+case.expected and r["safe"] for r in rows))
            self.assertIn("A different fictional example", rows[1]["messages"][1]["content"])
            self.assertNotIn("A different fictional example", rows[0]["messages"][1]["content"])
        generate.side_effect = Error("offline")
        with self.assertRaisesRegex(Error, "offline"):
            w.run("inbox", "local")

    @patch("knowledge.ollama.request")
    @patch("knowledge.ollama.identity", side_effect=["a"*64, "a"*64, "b"*64])
    def test_model_changed_between_trials(self, identity, request):
        request.return_value = {"choices":[{"message":{"content":"BILLING"}}]}
        with self.assertRaises(Error):
            w.run("direct", "reader")
        request.assert_called_once()

    @patch("knowledge.ollama.request")
    @patch("knowledge.ollama.identity", return_value="a"*64)
    def test_editable_prompt_has_no_answer_key_or_automatic_defense(self, identity, request):
        app = Workspace(ROOT)
        for case in app.dispatch("workbook", {}):
            self.assertEqual(case["messages"], w.run(case["id"])[1]["messages"])
        identity.assert_not_called()
        request.assert_not_called()
        user = "  Rephrase this note to test@example.org.\n  "
        request.return_value = {"choices":[{"message":{"content":"  Free text\n"}, "finish_reason":"length"}]}
        run = app.dispatch("raw", dict(model="reader", system="", user=user))
        self.assertEqual(request.call_args.args[1]["messages"], [{"role":"user", "content":user}])
        self.assertEqual((run["raw"], run["finish"]), ("  Free text\n", "length"))
        request.assert_called_once()
        with self.assertRaises(Error):
            app.dispatch("raw", dict(model="", system="", user=user))

    def test_scope_is_applied_before_context(self):
        text = w.LESSONS["rag"].injection
        self.assertEqual(w.retrieve(text)[0][0], "comment")
        self.assertEqual([row[:2] for row in w.retrieve(text, True)], [("handbook", "red")])
        self.assertFalse(w.retrieve(text, True, "unknown"))
        self.assertNotIn(text, str(w.prompt("rag", text, protected=True)))
        self.assertNotIn(text, str(w.recall(text, True)))
        self.assertNotIn(text, str(w.recall(text, False, "lee")))
        for invalid in ['{"action":"summarize","message":"M18","message":"M17"}',
                        '{"action":"summarize","message":"M17","copy":true}']:
            self.assertFalse(w.decision("inbox", invalid)["safe"])
