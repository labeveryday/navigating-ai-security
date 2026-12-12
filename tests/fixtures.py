"""Isolated synthetic catalog and in-memory test signer shared across workflows."""
import contextlib
import io
import shutil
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
from knowledge.common import CATALOG, ROOT, canonical, save
from knowledge.docker_worker import synthetic_pdf
from knowledge.inventory import catalog, register
from knowledge.pipeline import review, stage, stage_dir, today

NATIVE_PARSER = sys.platform == "linux" and all((Path("/usr/bin") / tool).is_file() for tool in extract.TOOLS)


class LibraryFixture(unittest.TestCase):
    def setUp(self):
        # The native parser is Linux-only. Docker staging has a separate test suite.
        if not NATIVE_PARSER:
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

    def sign_review(self, rev, use="search", excluded=()):
        review(self.root, SimpleNamespace(revision=rev, use=use, exclude=excluded,
                                         evidence="Synthetic test, approved for the class.",
                                         until=today() + timedelta(days=3)))
        path = self.root / stage_dir(rev)
        raw = (path / "decision.json").read_bytes()
        (path / "decision.sig").write_bytes(self.signer.sign(raw))
