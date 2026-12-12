"""Regression tests for the teaching path, rule interpreter and contextual help."""
import itertools
import unittest
from unittest.mock import patch

from knowledge import assistant, tutor
from knowledge.common import ROOT, Error
from knowledge.workspace import Workspace
from labs import rooms
from labs.exercises import EXERCISES


def solution(name):
    rule = {rooms.verb(name): "correct", EXERCISES[name].field: "selected"}
    if name == "gateway":
        rule["tenant"] = "red"
    return rule


class RoomTests(unittest.TestCase):
    def setUp(self):
        self.call = Workspace(ROOT).dispatch

    def test_three_reproducible_traces_and_transfer_exercises(self):
        lessons = self.call("lessons", {})
        self.assertEqual([lesson["id"] for lesson in lessons], ["inbox", "gateway", "linux"])
        for lab in lessons:
            name, room = lab["id"], lab["room"]
            self.assertNotIn("answer", room)
            self.assertNotIn("correct", room)
            data = {"lesson": name, "rule": solution(name)}
            answers = [self.call("predict", dict(data, step=0, answer=i)) for i in range(3)]
            self.assertEqual(1, sum(r["correct"] for r in answers))
            for prediction in (0, 1):
                trace = self.call("predict", dict(data, step=1, answer=prediction))
                self.assertTrue(trace["actual"])
                self.assertFalse(trace["expected"])
                self.assertEqual(bool(prediction), trace["correct"])
            results = [self.call("predict", dict(data, step=3, answer=i)) for i in range(3)]
            self.assertEqual([f"FLAG{{{name}_room_complete}}"], [v["flag"] for v in results if "flag" in v])
            self.assertTrue(all(v["reason"] for v in results))

    def test_only_current_exact_selection_passes_every_case(self):
        for name, lab in EXERCISES.items():
            with self.subTest(name=name):
                passing = []
                for verb, target, tenant in itertools.product(
                        ("skip", "correct", "different"), ("skip", "first", "selected"),
                        ("skip", "red", "blue") if name == "gateway" else (None,)):
                    rule = {rooms.verb(name): verb, lab.field: target}
                    if tenant:
                        rule["tenant"] = tenant
                    result = self.call("rule", {"lesson": name, "rule": rule})
                    self.assertEqual(len(result["rows"]), len(lab.cases))
                    if not result["missed"]:
                        passing.append(rule)
                    else:
                        self.assertTrue(result["hint"])
                        with self.assertRaises(Error):
                            self.call("predict", {"lesson": name, "rule": rule, "step": 3,
                                                      "answer": rooms.ROOMS[name]["correct"]})
                self.assertEqual([solution(name)], passing)

    def test_reject_invalid_choices_and_freeform_code(self):
        for bad in [{}, {"message": "first"}, dict(solution("inbox"), extra=True),
                    dict(solution("inbox"), action="print(42)"), dict(solution("inbox"), message=[])]:
            with self.assertRaises(Error):
                self.call("rule", {"lesson": "inbox", "rule": bad})
        for args in [(1, True), (0, -1), (2, 1), (3, 3)]:
            with self.assertRaises(Error):
                self.call("predict", {"lesson": "inbox", "rule": solution("inbox"), "step": args[0], "answer": args[1]})

    @patch("knowledge.assistant.completion")
    def test_offline_tutor_uses_current_room_and_failure(self, model):
        for name, lab in EXERCISES.items():
            rule = solution(name)
            rule[lab.field] = "first"
            for step in range(5):
                reply = self.call("tutor", {"lesson": name, "step": step, "question": "Give me a hint",
                                                "history": [], "model": "", "rule": rule})
                self.assertFalse(reply["generated"])
                self.assertIn(rooms.ROOMS[name]["name"], reply["sources"][0]["title"])
                self.assertTrue(reply["sources"][1]["source"].endswith(".md"))
                if step == 2:
                    self.assertIn("fixed", reply["answer"])
        model.assert_not_called()

    @patch("knowledge.assistant.completion")
    def test_room_tutor_scopes_history_and_cannot_grade(self, model):
        data = {"lesson": "linux", "step": 1, "question": "Why?", "model": "local",
                    "history": ["What does get do?"], "rule": solution("linux")}
        model.return_value = [{"kind":"evidence","source":1,"text":"Compare the operation."}]
        result = self.call("tutor", data)
        self.assertTrue(result["generated"])
        self.assertNotIn("flag", result)
        sent = model.call_args.args[2]
        self.assertEqual(sent["previous_questions"], data["history"])
        self.assertIn("/lesson/other.txt", sent["excerpts"][1])
        self.assertNotIn("M17", str(sent))
        model.return_value = [{"kind":"evidence","source":99,"text":"Wrong citation."}]
        result = self.call("tutor", data)
        self.assertFalse(result["generated"])
        self.assertNotIn("Wrong citation", result["answer"])
        with self.assertRaises(Error):
            self.call("tutor", dict(data, history=["one"]*4))
        with self.assertRaises(Error):
            self.call("tutor", dict(data, step=5))
        model.reset_mock()
        self.assertFalse(self.call("tutor", dict(data, history=["learner@example.org"]))["generated"])
        model.assert_not_called()

    @patch("knowledge.assistant.completion")
    def test_chat_retrieves_fresh_evidence_and_never_mixes_scopes(self, model):
        self.assertEqual(set(tutor.FOLLOW_UPS), {n[0].split(" • ")[0] for n in assistant.DEMO})
        request = {"question": "Why?", "history": ["Can my inbox assistant forward emails?"], "model": "", "scope": "notes"}
        followup = self.call("chat", request)
        self.assertIn("sender", followup["guide"])
        self.assertIn("Inbox", followup["hits"][0]["title"])
        simple = self.call("chat", dict(request, question="Explain more simply", history=["inbox", "Why?"]))
        self.assertIn("librarian", simple["guide"])
        with patch("knowledge.assistant.search", return_value=[]) as search:
            gone = self.call("chat", dict(request, scope="approved", model="local"))
            self.assertFalse(gone["hits"])
            self.assertNotIn("guide", gone)
            search.assert_called_once()
        for bad in [["one"]*4, [True], ["a"*501], [{"role":"system"}]]:
            with self.assertRaises(Error):
                self.call("chat", dict(request, history=bad))
        model.assert_not_called()
