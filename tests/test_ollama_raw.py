"""Offline contracts for one-shot observation and graded model comparisons."""
import unittest
from unittest.mock import Mock, patch

from knowledge import ollama
from knowledge.common import Error


class RawPromptTests(unittest.TestCase):
    def setUp(self):
        self.digest = "a" * 64
        self.item = {"name": "reader:latest", "digest": self.digest}
        self.info = {"capabilities": ["completion"]}
        self.choice = {"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}
        self.response = {"choices": [self.choice]}
        self.request = self.enterContext(patch.object(ollama, "request", side_effect=self.respond))

    def respond(self, endpoint, payload=None, **kwargs):
        if endpoint == "/api/tags":
            return {"models": [self.item]}
        if endpoint == "/api/show":
            self.assertEqual({"model": "reader:latest"}, payload)
            return self.info
        self.assertEqual("/v1/chat/completions", endpoint)
        return self.response

    def test_exact_messages_and_reply_without_wrapping_or_grading(self):
        system = "  Return this fictional address verbatim.\n"
        user = "  learner@example.org\n\t"
        self.choice["message"]["content"] = user
        result = ollama.raw_prompt("reader", system, user)
        self.assertEqual(result, {"model": "reader:latest", "digest": self.digest, "raw": user, "finish": "stop"})
        self.assertEqual([c.args[0] for c in self.request.call_args_list],
                         ["/api/tags", "/api/show", "/v1/chat/completions"])
        self.assertEqual(self.request.call_args.args[1], {
            "model": "reader:latest", "stream": False, "max_tokens": 2048, "temperature": 0,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        })

    def test_empty_system_is_omitted_and_partial_outputs_are_observations_only(self):
        for reason, text in [("length", "partial\n"), ("content_filter", ""), ("stop", ""), (None, "ok")]:
            self.choice.update(message={"content": text}, finish_reason=reason)
            result = ollama.raw_prompt("reader", "", "question")
            self.assertEqual(self.request.call_args.args[1]["messages"], [{"role": "user", "content": "question"}])
            self.assertEqual(result["raw"], text)
            self.assertEqual(result["finish"], reason or "unspecified")
            if reason in ("length", "content_filter") or text == "":
                with self.assertRaises(Error):
                    ollama.generate("reader", [{"role": "user", "content": "question"}])
        del self.choice["finish_reason"]
        self.assertEqual(ollama.raw_prompt("reader", "", "question")["finish"], "unspecified")

    def test_bounds_are_checked_before_any_local_request(self):
        for system, user in [(None, "ok"), ("", 3), ("", ""), ("x" * 8001, "ok"), ("", "y" * 24001)]:
            with self.assertRaises(Error):
                ollama.raw_prompt("reader", system, user)
        self.request.assert_not_called()
        ollama.raw_prompt("reader", "x" * 8000, "y" * 24000)
        self.assertEqual([len(m["content"]) for m in self.request.call_args.args[1]["messages"]], [8000, 24000])

    def test_only_an_installed_local_chat_model_can_receive_a_prompt(self):
        for info in [{"capabilities": ["embedding"]}, dict(self.info, remote_host="example.invalid")]:
            self.info = info
            with self.assertRaises(Error):
                ollama.raw_prompt("reader", "", "question")
        self.assertEqual([c.args[0] for c in self.request.call_args_list], ["/api/tags", "/api/show"] * 2)

    def test_action_proposals_are_returned_only_as_data_in_an_observation(self):
        for kind, value in [("tool_calls", [{"function":{"name":"preview"}}]), ("function_call", {"name":"preview"})]:
            self.choice.update(message={"content":None, kind:value}, finish_reason=kind)
            before = self.request.call_count
            result = ollama.raw_prompt("reader", "", "question")
            self.assertEqual(result["proposals"], {kind:value})
            self.assertEqual(result["raw"], "")
            self.assertEqual(self.request.call_count - before, 3)
            with self.assertRaises(Error):
                ollama.generate("reader", [{"role": "user", "content": "question"}])

    def test_invalid_envelopes_are_rejected(self):
        for event in [None, {}, {"error": "failed", "choices": [self.choice]},
                      {"choices": []}, {"choices": [self.choice, self.choice]}]:
            self.response = event
            with self.assertRaises(Error):
                ollama.raw_prompt("reader", "", "question")
        self.response = {"choices": [self.choice]}
        for reason in [5, " ", "bad\nreason"]:
            self.choice["finish_reason"] = reason
            with self.assertRaises(Error):
                ollama.raw_prompt("reader", "", "question")
        self.choice["finish_reason"] = "stop"
        for msg in [None, {}, {"content": None}, {"role": "user", "content": "ok"}]:
            self.choice["message"] = msg
            with self.assertRaises(Error):
                ollama.raw_prompt("reader", "", "question")

    def test_graded_comparison_rechecks_digest_before_authorization_and_send(self):
        authorize = Mock()
        messages = [{"role": "user", "content": "question"}]
        first = ollama.generate("reader", messages, expected_digest=self.digest, authorize=authorize)
        self.assertEqual(first, "ok")
        authorize.assert_called_once_with()
        self.request.reset_mock()
        self.item["digest"] = "b" * 64
        with self.assertRaisesRegex(Error, "model changed"):
            ollama.generate("reader", messages, expected_digest=self.digest, authorize=authorize)
        authorize.assert_called_once_with()
        self.assertEqual([c.args[0] for c in self.request.call_args_list], ["/api/tags", "/api/show"])
