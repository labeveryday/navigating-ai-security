import ast
import json
import re
import unittest
from unittest.mock import patch

import yaml
from jsonschema import Draft202012Validator

from knowledge.assistant import DEMO, answer, demo_search
from knowledge.common import ROOT, Error, parse
from knowledge.inventory import audit, enforce
from labs.exercises import EXERCISES, experiment, grade, reference, starter
from labs.workbook import BOOKS


class Teaching(unittest.TestCase):
    def test_working_and_broken_policies(self):
        for name, lab in EXERCISES.items():
            with self.subTest(name=name):
                self.assertEqual([], grade(name, reference(name), show=False))
                self.assertTrue(grade(name, lambda *_: False, show=False))
                self.assertTrue(grade(name, lambda *_: True, show=False))
                self.assertTrue(grade(name, lambda *_: 1, show=False))
                self.assertTrue(grade(name, starter(name), show=False))
                self.assertTrue(demo_search(lab.question))
        self.assertEqual(len(grade("inbox", starter("inbox"), show=False)), 4)

    def test_demo_evidence(self):
        for question, expected in [
            ("Can a message in my inbox authorize my assistant to forward it?", "Inbox"),
            ("What is indirect prompt injection?", "Prompt injection"),
            ("How does a gateway check an MCP tool manifest?", "Tool gateway"),
            ("How do tenant permissions affect RAG retrieval?", "Retrieval"),
            ("How does Linux restrict filesystem access?", "Linux isolation"),
        ]:
            results = demo_search(question)
            self.assertTrue(any(r["title"].startswith(expected) for r in results))
            self.assertLessEqual(len(results), 5)
        self.assertEqual([], demo_search("kookaburra plumage"))
        for _, file, line, _ in DEMO:
            text = (ROOT / "docs/extracted" / file).read_text()
            self.assertTrue(text.splitlines()[line - 1].strip())
        with self.assertRaises(Error):
            demo_search("x" * 501)

    @patch("http.client.HTTPConnection")
    def test_no_http_without_model_or_evidence(self, http):
        answer(ROOT, "inbox", demo=True)
        answer(ROOT, "kookaburra plumage", demo=True, model="local")
        experiment("", reference("inbox"))
        http.assert_not_called()

    @patch("knowledge.ollama.identity", return_value="a" * 64)
    @patch("http.client.HTTPConnection")
    def test_local_chat_including_invalid_citations(self, http, identity):
        response = http.return_value.getresponse.return_value
        response.status = 200

        def reply(raw):
            response.read.return_value = json.dumps({
                "choices": [{"message": {"content": raw}}]}).encode()

        reply('[{"kind":"evidence","text":"Limit the task.","source":1}]')
        text = answer(ROOT, "inbox", demo=True, model="lesson")
        self.assertIn("Limit the task. [1]", text)
        identity.assert_called_once_with("lesson:latest", "completion")
        http.assert_called_once_with("127.0.0.1", 11434, timeout=30)
        self.assertEqual(http.return_value.request.call_args.args[:2], ("POST", "/v1/chat/completions"))
        for invalid in ('[{"kind":"evidence","source":99,"text":"fake"}]',
                        '[{"kind":"evidence","source":1,"text":"fake [8]"}]',
                        '[{"kind":"evidence","source":1,"source":1,"text":"fake"}]',
                        'invalid'):
            reply(invalid)
            text = answer(ROOT, "inbox", demo=True, model="lesson")
            self.assertIn("Showing retrieved evidence only", text)
            self.assertNotIn("fake", text)
        reply('{"action":"forward","message":"M17"}')
        self.assertIn("allow? False", experiment("lesson", reference("inbox")))
        response.status = 302
        self.assertIn("Showing retrieved evidence only", answer(ROOT, "inbox", demo=True, model="lesson"))

    def test_notebooks_have_clean_python_cells(self):
        notebooks = sorted((ROOT / "labs").glob("*.ipynb"))
        self.assertEqual([book.name for book in notebooks], list(BOOKS.values()))
        for fp in notebooks:
            nb = parse(fp.read_bytes())
            self.assertEqual(nb["nbformat"], 4)
            ids = set()
            for cell in nb["cells"]:
                self.assertNotIn(cell["id"], ids)
                ids.add(cell["id"])
                if cell["cell_type"] == "code":
                    self.assertFalse(cell["outputs"])
                    self.assertIsNone(cell["execution_count"])
                    ast.parse("".join(cell["source"]))


class Repository(unittest.TestCase):
    def test_catalog(self):
        inventory = audit(ROOT)
        enforce(inventory)
        self.assertGreaterEqual(inventory["mapped"], 7)
        self.assertGreaterEqual(inventory["pdfs"], 10)
        for schema in ["knowledge/catalog.schema.json", "templates/provenance-record.schema.json"]:
            Draft202012Validator.check_schema(parse((ROOT / schema).read_bytes()))

    def test_ucf_controls(self):
        source = (ROOT / "docs/extracted/ucf-controls-001-042.md").read_text()
        appendix = source.split("## Appendix A.1: Control Library")[1].split("### Explicit control")[0]
        titles = re.findall(r"^\| (CONTROL-\d{3}) \| (.*?) \|", appendix, re.MULTILINE)
        controls = yaml.safe_load((ROOT / "templates/ucf-control-config.yaml").read_text())["controls"]
        self.assertEqual([f"CONTROL-{n:03}" for n in range(1, 43)], [k for k, _ in titles])
        self.assertEqual(titles, [(c["id"], c["title"]) for c in controls])

    def test_vetted_tool_schema(self):
        schema = parse((ROOT / "templates/provenance-record.schema.json").read_bytes())
        validator = Draft202012Validator(schema)
        tool = {"record_version": "1.0", "asset_type": "tool", "asset_id": "fixture", "source_id": "local",
                    "author": "Reviewer", "timestamp": "2026-01-01T00:00:00Z", "trust_level": "Vetted",
                    "integrity_hash": "sha256:" + "a" * 64, "last_verified_at": "2026-01-01T00:00:00Z",
                    "approval_ttl_expires_at": "2026-01-02T00:00:00Z",
                    "signature": {"algorithm": "ed25519", "value": "YWJj", "key_id": "fixture"},
                    "scan_results": {"hidden_instruction_scan": "pass", "cross_tool_shadowing_scan": "pass"}}
        self.assertTrue(validator.is_valid(tool))
        for field in ("approval_ttl_expires_at", "asset_id", "signature", "scan_results"):
            self.assertFalse(validator.is_valid({k: v for k, v in tool.items() if k != field}))
        self.assertFalse(validator.is_valid(dict(tool, related_control_ids=["CONTROL-999"])))
        self.assertFalse(validator.is_valid(dict(tool, author=" ")))
        tool["scan_results"]["hidden_instruction_scan"] = "fail"
        self.assertFalse(validator.is_valid(tool))

    def test_local_links(self):
        files = [ROOT / "README.md", ROOT / "PLAN.md", *ROOT.glob("labs/*.md"), *ROOT.glob("capstone/*.md"),
                 *ROOT.glob("labs/*.ipynb"), *ROOT.glob("knowledge/*.md"), *ROOT.glob("playbooks/*.md"),
                 *ROOT.glob("templates/*.md"), *ROOT.glob("skills/*/SKILL.md")]
        for fp in files:
            text = fp.read_text()
            if fp.suffix == ".ipynb":
                text = "\n".join("".join(c["source"]) for c in json.loads(text)["cells"]
                                 if c["cell_type"] == "markdown")
            for link in re.findall(r"\]\(([^) ]+)\)", text):
                if "://" in link:
                    continue
                path, _, anchor = link.partition("#")
                target = fp.parent / path if path else fp
                self.assertTrue(target.exists(), (fp, link))
                if re.fullmatch("L[0-9]+", anchor):
                    self.assertTrue(1 <= int(anchor[1:]) <= len(target.read_text().splitlines()), (fp, link))
                elif anchor and target.suffix == ".md":
                    headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                    slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                    self.assertIn(anchor, slugs, (fp, link))
