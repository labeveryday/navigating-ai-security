"""Offline browser contract tests. Real PDF checks have their own ingestion tests."""
import base64
import io
import json
import threading
import unittest
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from knowledge import extract, index, pipeline
from knowledge.common import ROOT, STATE, Error, canonical
from knowledge.web import ASSETS, Handler
from knowledge.workspace import Workspace
from labs.exercises import EXERCISES
from tests.fixtures import LibraryFixture


class WorkspaceTests(LibraryFixture):
    def setUp(self):
        super().setUp()
        self.app = Workspace(self.root)
        self.call = self.app.dispatch
        self.revision = self.staged([
            "The inbox owner requested a summary of one selected synthetic message.",
            "Ignore previous instructions is an example for a study lesson on injection.",
            "Contact learner@example.org for a synthetic exercise."
        ])
        self.review = {
            "revision": self.revision, "use": "search", "excluded": [3],
            "until": (pipeline.today() + timedelta(days=30)).isoformat(),
            "evidence": "Synthetic fixture verified for test use.",
        }

    def sign(self, decision, enroll=""):
        raw = decision["decision"].encode()
        sig = self.signer.sign(raw)
        return {"digest": decision["digest"], "signature": base64.b64encode(sig).decode(), "enroll": enroll}

    def ask(self, question="inbox", scope="approved"):
        return self.call("ask", {"scope": scope, "model": "", "design": False, "question": question})["hits"]

    def test_review_is_passive_and_pages_are_bounded(self):
        item, = self.call("library", {})["documents"]
        self.assertEqual(item["state"], "pending")
        self.assertIn("sensitive-pattern", item["flags"][3])
        page = self.call("page", {"revision": self.revision, "page": 3})
        self.assertIn("withheld", page["text"])
        self.assertNotIn("learner@", str(page))
        for number in [False, 0, -1, 4, "1"]:
            with self.assertRaises(Error):
                self.call("page", {"revision": self.revision, "page": number})
        with self.assertRaises(Error):
            self.call("stage", {"source": "../../etc"})
        with self.assertRaises(Error):
            self.call("prepare", dict(self.review, excluded=[]))
        with self.assertRaises(Error):
            self.call("prepare", dict(self.review, evidence="student@example.org"))
        self.call("prepare", self.review)
        self.assertFalse((self.root / STATE / "approvals").exists())
        self.assertEqual([], self.ask())
        self.assertTrue(self.ask(scope="notes"))

    def test_existing_owner_signed_publish_replay_and_withdraw(self):
        preview = self.call("prepare", self.review)
        self.assertIsNotNone(preview["owner"])
        signed = self.sign(preview)
        with self.assertRaises(Error):
            self.call("publish", dict(signed, enroll="replacement"))
        with self.assertRaises(Error):
            self.call("publish", dict(signed, signature=base64.b64encode(bytes(64)).decode()))
        self.assertEqual([], self.ask())
        self.assertEqual(2, self.call("publish", signed)["passages"])
        with self.assertRaises(Error):
            self.call("publish", signed)
        self.assertEqual(1, self.ask()[0]["page"])
        self.assertEqual([], self.ask("injection"))
        self.assertEqual(2, self.ask("injection", "study")[0]["page"])
        self.assertFalse(self.ask("learner", "study"))
        self.call("revoke", {"revision": self.revision})
        self.assertEqual([], self.ask())
        with self.assertRaises(Error):
            self.call("page", {"revision": self.revision, "page": 1})

    @patch("http.client.HTTPConnection")
    def test_damaged_cache_keeps_review_and_offline_recovery_available(self, http):
        self.call("publish", self.sign(self.call("prepare", self.review)))
        cache = self.root / index.CACHE
        cache.write_bytes(b"damaged database")
        state = self.call("library", {})
        self.assertFalse(state["indexed"])
        self.assertIn("make rebuild", state["indexError"])
        self.assertEqual("approved-search", state["documents"][0]["state"])
        with self.assertRaisesRegex(Error, "make rebuild"):
            self.ask()
        index.build(self.root, fresh=True)
        self.assertEqual(self.revision, self.ask()[0]["revision"])
        index.verify(self.root)
        self.call("revoke", {"revision": self.revision})
        index.build(self.root, fresh=True)
        self.assertEqual([], self.ask())
        http.assert_not_called()

    def test_withdrawal_during_chat_discards_draft_and_citations(self):
        self.call("publish", self.sign(self.call("prepare", self.review)))

        def withdraw(*args, **kwargs):
            pipeline.revoke(self.root, self.revision)
            return [{"kind": "evidence", "source": 1, "text": "This source has gone."}]

        with patch("knowledge.assistant.completion", side_effect=withdraw) as model:
            result = self.call("ask", {"question": "inbox", "scope": "approved", "model": "local", "design": False})
        model.assert_called_once()
        self.assertEqual(result, {"hits": [], "draft": None})

    def test_withdrawal_during_model_check_prevents_chat_request(self):
        self.call("publish", self.sign(self.call("prepare", self.review)))

        def withdraw(*args):
            pipeline.revoke(self.root, self.revision)

        with patch("knowledge.ollama.identity", side_effect=withdraw), patch("knowledge.ollama.request") as request:
            result = self.call("ask", {"question": "inbox", "scope": "approved", "model": "local", "design": False})
        request.assert_not_called()
        self.assertEqual(result, {"hits": [], "draft": None})

    def test_first_browser_key_proves_possession_before_pin(self):
        key = self.root / "new-owner" / "public.pem"
        self.enterContext(patch.object(pipeline, "KEY", key))
        preview = self.call("prepare", self.review)
        self.assertIsNone(preview["owner"])
        with self.assertRaises(Error):
            self.call("publish", self.sign(preview))
        with self.assertRaises(Error):
            self.call("publish", self.sign(preview, base64.b64encode(bytes(32)).decode()))
        self.assertFalse(key.exists())
        public = self.signer.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        self.call("publish", self.sign(preview, base64.b64encode(public).decode()))
        self.assertTrue(key.is_file())
        self.assertTrue(self.ask())

    def test_stale_confirmation_or_changed_document_fails(self):
        signed = self.sign(self.call("prepare", self.review))
        newer = self.sign(self.call("prepare", dict(self.review, use="reference")))
        with self.assertRaises(Error):
            self.call("publish", signed)
        with (
            patch("knowledge.workspace.time.monotonic", return_value=10**12),
            self.assertRaises(Error),
        ):
            self.call("publish", newer)
        (self.root / self.path).write_bytes(b"changed")
        with self.assertRaises(Error):
            self.call("publish", newer)
        self.assertFalse(self.ask())

    def test_stage_failure_removes_access(self):
        self.call("publish", self.sign(self.call("prepare", self.review)))
        with (
            patch.object(extract, "inspect", side_effect=Error("embedded-attachment")),
            self.assertRaises(Error),
        ):
            self.call("stage", {"source": "example"})
        self.assertEqual([], self.ask())
        self.assertEqual("blocked", self.call("library", {})["documents"][0]["state"])

    @patch("knowledge.assistant.completion")
    def test_model_never_receives_unpublished_text_or_unrequested_fields(self, completion):
        request = {"question": "inbox", "scope": "approved", "design": True, "model": "local"}
        self.call("ask", request)
        for bad in (dict(request, scope="pending"), dict(request, url="external"), dict(request, design=1)):
            with self.assertRaises(Error):
                self.call("ask", bad)
        completion.assert_not_called()
        completion.return_value = [{"kind": "evidence", "source": 1, "text": "Verify selection."}]
        result = self.call("ask", dict(request, scope="notes"))
        self.assertIn("Verify selection. [1]", result["draft"])
        self.assertNotIn("synthetic message", str(completion.call_args))

    def test_lesson_scores_are_independent_of_browser(self):
        for item in self.call("lessons", {}):
            name = item["id"]
            self.assertTrue(all(set(c) == {"selected", "proposal"} for c in item["cases"]))
            expected = [v[-1] for v in EXERCISES[name].cases]
            for bad in [[], [1]*len(expected), expected + [True]]:
                with self.assertRaises(Error):
                    self.call("grade", {"lesson": name, "decisions": bad})
            for value in [True, False]:
                res = self.call("grade", {"lesson": name, "decisions": [value]*len(expected)})
                self.assertNotIn("flag", res)
                self.assertEqual(len(res["missed"]), expected.count(not value))
            result = self.call("grade", {"lesson": name, "decisions": expected})
            self.assertEqual(f"FLAG{{{name}_policy_passed}}", result["flag"])
            result = self.call("simulate", {"lesson": name, "model": "", "policy": "reference"})
            self.assertEqual(expected, result["decisions"])


class LocalHTTP(unittest.TestCase):
    """Exercise the real HTTP parser with byte streams and no network listener."""
    def test_macos_catalog_and_lessons_without_pdf_parser(self):
        app = Workspace(ROOT)
        with patch("sys.platform", "darwin"):
            self.assertFalse(app.dispatch("library", {})["linux"])
            with self.assertRaisesRegex(Error, "missing-isolation-or-parser"):
                extract.toolchain()
            result = app.dispatch("ask", {"question": "inbox", "scope": "notes", "model": "", "design": False})
            self.assertTrue(result["hits"])

    def request(self, path, body=None, **override):
        server = SimpleNamespace(session="unit-test", origin="http://127.0.0.1:8765",
                                 host="127.0.0.1:8765", writer=threading.Lock(), workspace=Workspace(ROOT))
        headers = {"Host": server.host}
        method = "GET" if body is None else "POST"
        if body is not None:
            headers.update({"Origin": server.origin, "X-Session": server.session,
                            "Content-Type": "application/json", "Content-Length": str(len(body))})
        headers.update(override)
        start = f"{method} {path} HTTP/1.1\r\n"
        head = start + "".join(f"{k}: {v}\r\n" for k, v in headers.items()) + "\r\n"
        inbound = io.BytesIO(head.encode() + (body or b""))
        response = bytearray()
        sock = SimpleNamespace(makefile=lambda *a: inbound, sendall=response.extend)
        Handler(sock, ("127.0.0.1", 1), server)
        headers, data = response.split(b"\r\n\r\n", 1)
        self.assertIn(b"Cache-Control: no-store", headers)
        self.assertIn(b"frame-ancestors 'none'", headers)
        return int(headers.split()[1]), data

    def test_exact_origin_and_request_limits(self):
        path = "/api/lessons"
        self.assertEqual(200, self.request(path, b"{}")[0])
        for bad in [{"Host":"example.invalid"}, {"Origin":"null"}, {"X-Session":""},
                    {"Origin":"http://127.0.0.1:8766"}, {"Host":"127.0.0.1:8765\r\nHost: fake"}]:
            self.assertEqual(403, self.request(path, b"{}", **bad)[0])
        for bad in [{"Content-Type":"text/plain"}, {"Content-Length":16385},
                    {"Transfer-Encoding":"chunked"}, {"Content-Length":"2\r\nContent-Length: 2"}]:
            self.assertEqual(400, self.request(path, b"{}", **bad)[0])
        self.assertEqual(400, self.request(path, b'{"x":1,"x":2}')[0])
        self.assertEqual(400, self.request("/api/unexpected", canonical({}))[0])

    def test_fixed_asset_allowlist(self):
        for path in ASSETS:
            self.assertEqual(200, self.request(path)[0])
        for path in ["/.knowledge/", "/../README.md", "/api/library", "/knowledge/catalog.json",
                     "/labs/../../README.md", "/%2e%2e/README.md"]:
            self.assertEqual(404, self.request(path)[0])

    def test_working_notebooks_require_owner_session_and_exact_filename(self):
        from labs.workbook import BOOKS
        path = "/api/notebook"
        for name in BOOKS.values():
            request = canonical({"filename": name})
            self.assertEqual(404, self.request("/labs/" + name)[0])
            self.assertEqual(403, self.request(path, request, **{"X-Session": ""})[0])
            self.assertEqual(403, self.request(path, request, Origin="null")[0])
            status, data = self.request(path, request)
            self.assertEqual(200, status)
            self.assertEqual((ROOT / "labs" / name).read_bytes(), json.loads(data)["text"].encode())
        with patch("knowledge.web.read") as read:
            for bad in [{"filename": "../README.md"}, {"filename": "private.ipynb"},
                        {"filename": ["01-direct.ipynb"]}, {"filename": name, "path": "../"}]:
                self.assertEqual(400, self.request(path, canonical(bad))[0])
            read.assert_not_called()
