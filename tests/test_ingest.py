import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from knowledge import extract, pipeline
from knowledge.common import CATALOG, ROOT, STATE, Error, canonical, parse, save, sha
from knowledge.docker_worker import synthetic_pdf
from knowledge.index import CACHE, build, search, verify
from knowledge.inventory import audit, catalog, enforce, register
from knowledge.pipeline import approve, review, snapshot, stage, stage_dir, today


class Library(unittest.TestCase):
    def setUp(self):
        # The native parser is Linux-only. Docker staging has a separate test suite.
        if sys.platform != "linux":
            self.enterContext(patch.object(extract, "toolchain", return_value={"fixture": "synthetic"}))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        (self.root / "knowledge").mkdir()
        shutil.copyfile(ROOT / "knowledge/catalog.schema.json", self.root / "knowledge/catalog.schema.json")
        self.intake = self.root / "inbox"
        self.intake.mkdir()
        save(self.root, CATALOG, canonical({"version": 1, "documents": []}))
        self.path = "inbox/test.pdf"
        (self.root / self.path).write_bytes(synthetic_pdf())
        self.args = SimpleNamespace(file=self.path, id="example", title="Test fixture",
                                    publisher="Local", edition="1", license="Synthetic")
        register(self.root, self.args)
        # Synthetic keys exist only in memory for this test. Only public bytes go to disk.
        self.signer = Ed25519PrivateKey.generate()
        pub = self.root / "owner.pem"
        pub.write_bytes(self.signer.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
        self.enterContext(patch.object(pipeline, "KEY", pub))

    def staged(self, texts=None):
        content = texts or ["Only summarize the selected email in this fictional inbox for the learner."]
        with patch.object(extract, "inspect", return_value=(content, [])):
            return stage(self.root, self.path, catalog(self.root))[0]

    def sign(self, rev, use="search", excluded=()):
        review(self.root, SimpleNamespace(revision=rev, use=use, exclude=excluded,
                                         evidence="Synthetic test, approved for the class.",
                                         until=today() + timedelta(days=3)))
        path = self.root / stage_dir(rev)
        raw = (path / "decision.json").read_bytes()
        (path / "decision.sig").write_bytes(self.signer.sign(raw))

    def publish(self, **kwargs):
        rev = self.staged()
        self.sign(rev, **kwargs)
        approve(self.root, rev)
        build(self.root)
        return rev

    def test_inventory_is_read_only_and_matches_bytes(self):
        before = {p: p.stat().st_mtime_ns for p in self.root.rglob("*")}
        report = audit(self.root)
        self.assertEqual(report["pdfs"], 1)
        self.assertEqual(report["documents"][0]["sha256"], sha(synthetic_pdf()))
        self.assertEqual(report["documents"][0]["issues"], ["unknown-origin", "needs-extraction"])
        enforce(report)
        with self.assertRaises(Error):
            enforce(report, strict=True)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.root.rglob("*")})

    def test_duplicate_and_orphan(self):
        (self.intake / "renamed.pdf").write_bytes(synthetic_pdf())
        save(self.root, "docs/extracted/orphan.md", b"No source")
        report = audit(self.root)
        self.assertEqual(report["orphans"], ["docs/extracted/orphan.md"])
        self.assertTrue(all("duplicate" in r["issues"] for r in report["documents"]))
        self.args.file = "inbox/renamed.pdf"
        with self.assertRaises(Error):
            register(self.root, self.args)

    def test_links_and_escape_rejected(self):
        (self.intake / "copy.pdf").symlink_to(self.root / self.path)
        self.assertIn("unsafe-pdf", audit(self.root)["documents"][0]["issues"])
        for name in ["../test.pdf", "inbox/../test.pdf", "/tmp/test.pdf", "inbox/nested/test.pdf"]:
            with self.assertRaises(Error):
                snapshot(self.root, name, catalog(self.root))
        with self.assertRaises(Error):
            stage_dir("../approvals")

    def test_missing_and_changed(self):
        (self.root / self.path).write_bytes(b"different")
        self.assertIn("changed-pdf", audit(self.root)["documents"][0]["issues"])
        with self.assertRaisesRegex(Error, "changed-pdf"):
            stage(self.root, self.path, catalog(self.root))
        (self.root / self.path).rename(self.root / "missing")
        self.assertIn("missing-pdf", audit(self.root)["documents"][0]["issues"])

    def test_bad_input_and_duplicate_keys(self):
        with self.assertRaises(Error):
            parse(b'{"class":"user","class":"system"}')
        for bad in (b"empty", b"%PDF-1.7 /S /Launch %%EOF"):
            with self.assertRaises(Error):
                extract.inspect(bad)

    def test_parser_fails_closed(self):
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("pdfinfo", 20)):
            with self.assertRaisesRegex(Error, "parser-timeout"):
                extract.inspect(synthetic_pdf())
        with patch("subprocess.run", return_value=SimpleNamespace(returncode=125)):
            with self.assertRaisesRegex(Error, "isolation-unavailable"):
                extract.inspect(synthetic_pdf())

    def test_attachment_quarantined(self):
        fields = "Encrypted: no\nPages: 1\nJavaScript: no\nForm: none"
        with patch.object(extract, "invoke", side_effect=[(fields, False), ("", False),
                                                         ("1 embedded file", False)]):
            with self.assertRaisesRegex(Error, "held"):
                pipeline.run(self.root, SimpleNamespace(command="stage", file=self.path, all=False))
        self.assertFalse((self.root / STATE / "staged").exists())
        self.assertTrue(list((self.root / STATE / "quarantine").glob("*.json")))

    @unittest.skipUnless(sys.platform == "linux" and os.geteuid() != 0, "requires unprivileged Linux")
    def test_real_sandbox_and_publication(self):
        rev, report = stage(self.root, self.path, catalog(self.root))
        self.assertEqual(len(report["pages"]), 1)
        self.sign(rev)
        approve(self.root, rev)
        build(self.root)
        hit = search(self.root, "inbox")[0]
        self.assertEqual((hit["source"], hit["page"]), ("example", 1))
        self.assertIn("summarize", hit["text"])

    def test_no_implicit_approval_or_forged_signature(self):
        rev = self.staged()
        self.sign(rev)
        build(self.root)
        self.assertFalse(search(self.root, "inbox"))
        (self.root / stage_dir(rev) / "decision.sig").write_bytes(b"0" * 64)
        with self.assertRaisesRegex(Error, "signature"):
            approve(self.root, rev)

    def test_status_and_failed_recheck(self):
        def latest():
            return list(pipeline.status(self.root))[0]

        self.assertEqual(latest()["state"], "unstaged")
        rev = self.staged()
        self.assertEqual(latest()["state"], "pending")
        self.assertEqual(latest()["revision"], rev)
        self.sign(rev)
        approve(self.root, rev)
        build(self.root)
        self.assertEqual(latest()["state"], "approved-search")
        with patch.object(extract, "inspect", side_effect=Error("parser-timeout")):
            with self.assertRaisesRegex(Error, "held"):
                pipeline.run(self.root, SimpleNamespace(command="stage", file=self.path, all=False))
        self.assertEqual(latest()["state"], "blocked")
        self.assertFalse(search(self.root, "inbox"))
        with self.assertRaises(Error):
            verify(self.root)

    def test_idempotent_and_stale_index_denied(self):
        rev = self.publish()
        verify(self.root)
        index = self.root / CACHE
        original = index.read_bytes()
        build(self.root)
        self.assertEqual(original, index.read_bytes())
        self.assertEqual(search(self.root, "inbox")[0]["revision"], rev)
        (self.root / stage_dir(rev) / "draft.md").write_bytes(b"tampered")
        with self.assertRaises(Error):
            build(self.root)
        self.assertEqual(index.read_bytes(), original)
        self.assertEqual(search(self.root, "inbox"), [])

    def test_revocation_survives_stale_rollback(self):
        rev = self.publish()
        before = (self.root / CACHE).read_bytes()
        pipeline.run(self.root, SimpleNamespace(command="revoke", revision=rev))
        self.assertEqual(search(self.root, "inbox"), [])
        (self.root / CACHE).write_bytes(before)
        self.assertEqual(search(self.root, "inbox"), [])
        with self.assertRaises(Error):
            verify(self.root)

    def test_expiry_and_source_change(self):
        self.publish()
        with patch.object(pipeline, "today", return_value=today() + timedelta(days=3)):
            self.assertEqual(search(self.root, "inbox"), [])
        (self.root / self.path).write_bytes(b"changed")
        self.assertEqual(search(self.root, "inbox"), [])

    def test_study_only(self):
        self.publish(use="study")
        self.assertEqual(search(self.root, "inbox"), [])
        self.assertEqual(len(search(self.root, "inbox", study=True)), 1)

    def test_reference_only_and_no_promotion_by_edit(self):
        rev = self.publish(use="reference")
        self.assertFalse(search(self.root, "inbox", study=True))
        path = pipeline.approval_path(rev)
        record = parse((self.root / path).read_bytes())
        record["decision"]["use"] = "search"
        save(self.root, path, canonical(record))
        with self.assertRaises(Error):
            build(self.root)
        self.assertFalse(search(self.root, "inbox", study=True))

    def test_invalid_dates_and_out_of_range_exclusions(self):
        rev = self.staged()
        with self.assertRaisesRegex(Error, "invalid page"):
            self.sign(rev, excluded=[2])
        for offset in (0, 366):
            args = SimpleNamespace(revision=rev, use="study", exclude=[],
                                   evidence="Classroom test only.", until=today() + timedelta(days=offset))
            with self.assertRaisesRegex(Error, "expired"):
                review(self.root, args)

    def test_review_flags_and_exclusion(self):
        rev = self.staged(["fictional person@example.test", "A system prompt in an educational example"])
        self.assertNotIn("person@example.test", (self.root / stage_dir(rev) / "draft.md").read_text())
        self.assertNotIn("person@example.test", (self.root / stage_dir(rev) / "report.json").read_text())
        with self.assertRaisesRegex(Error, "sensitive"):
            self.sign(rev)
        self.sign(rev, excluded=[1])
        approve(self.root, rev)
        build(self.root)
        self.assertFalse(search(self.root, "person", study=True))
        self.assertFalse(search(self.root, "educational"))
        self.assertEqual(search(self.root, "educational", study=True)[0]["page"], 2)
