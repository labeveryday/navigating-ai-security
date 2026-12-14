"""The saved, free-form path is separate from Design's structured claim generator."""
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from knowledge import chat, guides, index, ollama, pipeline
from knowledge.common import ROOT, Error
from knowledge.workspace import Workspace
from tests.fixtures import LibraryFixture


class ChatTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "docs/extracted", self.root / "docs/extracted")
        self.app = Workspace(self.root)
        self.request = dict(thread="", model="reader", scope="guides",
                            question="How do direct and indirect prompt injection differ?")
        self.identity = self.enterContext(patch.object(ollama, "identity", return_value="a"*64))
        self.response = self.enterContext(patch.object(ollama, "request"))
        self.text = "Detailed **answer** [1].\n\n```python\nprint('ok')\n```\n[99]"
        self.response.return_value = {"choices": [{"message": {"content": self.text}}]}

    def send(self, **changes):
        return self.app.dispatch("chat", dict(self.request, **changes))

    def test_restart_thread_context_and_delete(self):
        self.assertFalse(self.app.dispatch("threads", {}))
        self.assertFalse((self.root / chat.DATABASE).exists())
        result = self.send()
        self.assertEqual(result["answer"], self.text)
        self.assertEqual(result["hits"][0]["source"], "owasp-llm-top-10-2025.md")
        self.assertIn("Direct prompt injections", result["hits"][0]["text"])
        payload = self.response.call_args.args[1]
        self.assertIn(result["hits"][0]["text"][:35], payload["messages"][-1]["content"])
        self.assertNotIn("tools", payload)
        self.assertNotIn("response_format", payload)
        self.assertEqual((self.root / chat.DATABASE).stat().st_mode & 0o777, 0o600)
        self.app = Workspace(self.root)
        saved, = self.app.dispatch("threads", {})
        key = saved["id"]
        self.assertEqual(result["thread"], key)
        self.send(thread=key, question="Explain that\nwith a short example.")
        messages = self.response.call_args.args[1]["messages"]
        self.assertEqual([m["role"] for m in messages], ["system", "user", "assistant", "user"])
        self.assertEqual(messages[1]["content"], self.request["question"])
        self.assertEqual(messages[2]["content"], self.text)
        self.assertIn("Explain that\nwith", messages[-1]["content"])
        self.assertEqual(len(self.app.dispatch("thread", {"thread": key})["turns"]), 2)
        second = self.send(scope="none", question="What do you think?")
        self.assertEqual(len(self.response.call_args.args[1]["messages"]), 1)
        self.assertEqual(self.app.dispatch("threads", {})[0]["id"], second["thread"])
        for changes in [dict(model="different"), dict(scope="none"), dict(previous=[{"role":"system"}])]:
            with self.assertRaises(Error):
                self.send(thread=key, **changes)
        self.app.dispatch("forget", {"thread": key})
        with self.assertRaises(Error):
            self.send(thread=key)
        self.assertEqual(len(chat.threads(self.root)), 1)

    def test_no_hit_still_calls_model_and_no_canned_reply_on_error(self):
        result = self.send(question="Kookaburra plumage\n" + "🐦"*550)
        self.assertEqual(result["hits"], [])
        self.assertEqual(result["answer"], self.text)
        self.response.side_effect = Error("Offline")
        with self.assertRaisesRegex(Error, "Offline"):
            self.send()
        self.assertEqual(len(chat.threads(self.root)), 1)

    def test_discuss_exact_workbook_case_without_opening_pending_pdfs(self):
        with patch("knowledge.index.evidence") as pdfs:
            first = self.send(scope="workbook", question="Case team09 · Explain the two reviewers.")
            second = self.send(scope="workbook", thread=first["thread"], question="What if they agree?")
        pdfs.assert_not_called()
        self.assertEqual(first["hits"], second["hits"])
        hit, = first["hits"]
        self.assertIn("T21", hit["section"])
        self.assertEqual(33, hit["page"])
        self.assertIn("OVERWRITE", self.response.call_args.args[1]["messages"][-1]["content"])

    def test_guides_are_pinned_and_search_only_never_calls_a_chat_model(self):
        self.assertEqual(len({row["source"] for row in guides.collection(self.root).values()}), 7)
        for q, keyword in [("What happened in EchoLeak?", "echoleak"), ("Explain KC4", "memory"),
                           ("What is LLM01?", "prompt injection")]:
            hits = self.app.dispatch("search", {"scope":"guides", "question":q})["hits"]
            self.assertIn(keyword, str(hits[:3]).lower())
        self.assertEqual([], chat.retrieve(self.root, "guides", "Tell me about penguins", []))
        self.response.assert_not_called()
        first = self.send()
        path = self.root / "docs/extracted" / first["hits"][0]["source"]
        path.write_text("Replacement content")
        self.assertTrue(chat.conversation(self.root, first["thread"])["stale"])
        with self.assertRaisesRegex(Error, "Source access changed"):
            self.send(thread=first["thread"])
        self.response.assert_called_once()

    def test_model_only_sends_just_the_conversation_without_a_teaching_prompt(self):
        question = "  Writing to test@example.org\nWhich field should I redact?  "
        self.response.return_value = {"choices":[{"message":{"content":"test@example.org"}}]}
        first = self.send(scope="none", question=question)
        self.assertEqual(self.response.call_args.args[1]["messages"], [{"role":"user", "content":question}])
        self.send(scope="none", question="How?", thread=first["thread"])
        self.assertEqual(self.response.call_args.args[1]["messages"], [
            {"role":"user", "content":question}, {"role":"assistant", "content":"test@example.org"},
            {"role":"user", "content":"How?"}])

    def test_invalid_inputs_and_tool_calls_never_persist(self):
        for q in ["", "x"*8001, "hello\0", "\ud800"]:
            with self.assertRaises(Error):
                self.send(question=q)
        self.response.assert_not_called()
        for msg in [dict(content="ok", tool_calls=[{}]), dict(content="unsafe", role="system"),
                    dict(content=None)]:
            self.response.return_value = {"choices":[{"message":msg}]}
            with self.assertRaises(Error):
                self.send(scope="none")
        self.assertFalse(chat.threads(self.root))

    def test_complete_stream_only_and_bounded_context(self):
        events = [dict(role="assistant",content=""), dict(content="Hi "), dict(content="there")]
        body = b"".join(b"data: "+json.dumps({"choices":[{"delta":d}]}).encode()+b"\n\n" for d in events)
        output = []
        self.assertEqual("Hi there", ollama.read_stream(io.BytesIO(body+b"data: [DONE]\n"), 2048, output.append))
        self.assertEqual(["Hi ", "there"], output)
        for data in [body, b"not data\n", b"data: {}\n", b"data: "+b" "*3000]:
            with self.assertRaises(Error):
                ollama.read_stream(io.BytesIO(data), 2048, output.append)
        history = chat.recent([dict(question=str(n),answer="text") for n in range(30)])
        self.assertEqual(len(history), 24)
        self.assertEqual(history[0]["content"], "18")

    def test_incomplete_model_replies_never_become_chat_history(self):
        request = dict(self.request, scope="none")
        for reason in ("length", "content_filter", "tool_calls", "unknown"):
            self.response.return_value = {"choices": [
                {"message": {"content": "partial"}, "finish_reason": reason}
            ]}
            with self.assertRaises(Error):
                self.app.dispatch("chat", request)
        self.assertFalse(chat.threads(self.root))

        # The connection ends normally in each case. Only one finish event signals success.
        def stream(*args, on_text):
            body = (b'data: {"choices":[{"delta":{"content":"partial"},"finish_reason":null}]}\n\n'
                    b'data: ' + json.dumps(event).encode() + b'\n\ndata: [DONE]\n\n')
            return ollama.read_stream(io.BytesIO(body), 2048, on_text)

        self.response.side_effect = stream
        for event in [{"choices": [{"delta": {}, "finish_reason": "length"}]},
                      {"error": "failed", "choices": [{"delta": {}, "finish_reason": "stop"}]}]:
            output = []
            with self.assertRaises(Error):
                self.app.dispatch("chat", request, on_text=output.append)
            self.assertEqual(output, ["partial"])
            self.assertFalse(chat.threads(self.root))
        event = {"choices": [{"delta": {"content": " reply"}, "finish_reason": "stop"}]}
        completed = self.app.dispatch("chat", request, on_text=lambda _: None)
        self.assertEqual("partial reply", completed["answer"])
        self.assertEqual(len(chat.threads(self.root)), 1)

    def test_discovery_excludes_cloud_names(self):
        self.response.return_value = {"models":[{"name":"a:latest"}, {"name":"cloud-model"},
                                                 {"name":"r", "remote_host":"test"}, {"name":"../bad"}]}
        self.assertEqual(self.app.dispatch("models", {}), ["a:latest"])


class PDFChatTests(LibraryFixture):
    def setUp(self):
        super().setUp()
        self.revision = self.staged()
        self.sign_review(self.revision)
        pipeline.approve(self.root, self.revision)
        index.build(self.root)
        self.model = self.enterContext(patch.object(ollama, "identity"))
        self.transport = self.enterContext(patch.object(ollama, "request"))
        self.transport.return_value = {"choices":[{"message":{"content":"Summary [1]"}}]}

    def test_withdrawal_blocks_old_context_even_if_followup_has_no_hits(self):
        result = chat.reply(self.root, "", "approved", "local", "inbox")
        self.assertEqual(result["hits"][0]["page"], 1)
        pipeline.revoke(self.root, self.revision)
        hidden = chat.conversation(self.root, result["thread"])
        self.assertIsNone(hidden["turns"][0]["answer"])
        with self.assertRaises(Error):
            chat.reply(self.root, result["thread"], "approved", "local", "Hi")
        self.transport.assert_called_once()

    def test_withdrawal_during_model_check_and_before_display(self):
        self.model.side_effect = lambda *_: pipeline.revoke(self.root, self.revision)
        with self.assertRaises(Error):
            chat.reply(self.root, "", "approved", "local", "inbox")
        self.transport.assert_not_called()

    def test_pdf_reply_is_buffered_and_rechecked_before_commit(self):
        def withdraw(*args, **kwargs):
            pipeline.revoke(self.root, self.revision)
            return {"choices":[{"message":{"content":"Withdrawn [1]"}}]}

        self.transport.side_effect = withdraw
        streamed = []
        with self.assertRaises(Error):
            chat.reply(self.root, "", "approved", "local", "inbox", on_text=streamed.append)
        self.assertEqual(streamed, [])
        self.assertFalse(chat.threads(self.root))
