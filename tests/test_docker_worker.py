"""No Docker socket needed. Exercise the Mac workflow with synthetic worker replies."""
import io
import os
import sys
import tarfile
import unittest
from unittest.mock import patch

from knowledge import docker_worker as worker, extract, index, pipeline
from knowledge.common import Error, canonical, save, sha
from knowledge.workspace import Workspace
from tests import test_ingest


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.lib = test_ingest.Library()
        self.lib.setUp()
        self.addCleanup(self.lib.doCleanups)
        self.root = self.lib.root
        self.call = Workspace(self.root).dispatch
        sources = {n: sha(raw) for n, raw in worker.files().items()}
        probes = {n: sources[n] for n in ("_isolate.py", "extract.py", "docker_entry.py")}
        probes.update({n: sha(n.encode()) for n in extract.TOOLS})
        self.image = "sha256:" + "f" * 64
        self.record = {"image": self.image, "sources": sources, "tools": probes}
        self.sample = worker.synthetic_pdf()
        self.response = {"input": sha(self.sample), "tools": probes, "warnings": [],
                         "pages": ["Sample inbox policy for the fictional classroom. Only summarize the selected email."]}

    def test_minimal_build_context_and_runtime(self):
        with tarfile.open(fileobj=io.BytesIO(worker.context())) as archive:
            self.assertEqual(set(archive.getnames()), {"Dockerfile"} | {"knowledge/" + n for n in worker.SCRIPTS})
            self.assertTrue(all(member.isfile() for member in archive))
        local = ["docker", "--host", "unix:///local.sock"]
        def fake(args, *, input, stdout, stderr, check, timeout):
            self.assertEqual(args[:4], local + ["run"])
            self.assertEqual(args[-1], self.image)
            for flag in ("--rm", "--pull=never", "--network=none", "--read-only", "--cap-drop=ALL",
                         "--user=65532:65532", "--security-opt=no-new-privileges=true", "--log-driver=none",
                         "--memory=768m", "--cpus=1", "--pids-limit=32"):
                self.assertIn(flag, args)
            self.assertFalse(any(x.startswith(("-v", "--mount", "--volume")) for x in args))
            self.assertIn("--env=HTTPS_PROXY=", args)
            self.assertIn("--env=http_proxy=", args)
            self.assertEqual(input, self.sample)
            self.assertTrue(check and timeout <= 130)
            stdout.write(canonical(self.response))
        with patch.object(worker, "docker", return_value=local), patch("subprocess.run", side_effect=fake):
            self.assertEqual(self.response, worker.run(self.image, self.sample))
            with self.assertRaises(Error):
                worker.run("unstable-tag:latest", self.sample)

    def test_remote_context_is_rejected(self):
        with patch.dict(os.environ, {"DOCKER_HOST": "tcp://example.invalid"}):
            with self.assertRaises(Error):
                worker.docker()
        with patch.dict(os.environ, {"DOCKER_HOST": ""}), patch("subprocess.check_output", return_value="ssh://remote"):
            with self.assertRaises(Error):
                worker.docker()
        with patch.dict(os.environ, {"DOCKER_HOST": "unix:///local.sock"}):
            self.assertEqual(["docker", "--host", "unix:///local.sock"], worker.docker())

    def test_pin_requires_successful_smoke_test(self):
        with patch.object(worker, "docker", return_value=["docker"]), patch("subprocess.run"), \
                patch("subprocess.check_output", return_value=self.image), patch.object(worker, "run") as run:
            run.return_value = dict(self.response, input="missing")
            with self.assertRaises(Error):
                worker.pin(self.root)
            self.assertFalse((self.root / worker.PIN).exists())
            run.return_value = self.response
            self.assertEqual(self.image, worker.pin(self.root))
            self.assertEqual(self.record, worker.pinned(self.root))

    def test_mac_stage_review_offline_search_and_drift(self):
        save(self.root, worker.PIN, canonical(self.record))
        with patch.object(sys, "platform", "darwin"), patch.object(worker, "run", return_value=self.response) as run, \
                patch.object(extract, "toolchain", side_effect=AssertionError("Unexpected native parser")):
            self.assertTrue(self.call("library", {})["worker"])
            revision = self.call("stage", {"source": "example"})["revision"]
            self.assertFalse(index.search(self.root, "email"))
            self.lib.sign(revision)
            pipeline.approve(self.root, revision)
            index.build(self.root)
            index.verify(self.root)
            self.assertEqual(1, index.search(self.root, "email")[0]["page"])
            run.assert_called_once_with(self.image, self.sample)
            changed = dict(self.record, image="sha256:" + "a" * 64)
            save(self.root, worker.PIN, canonical(changed))
            self.assertFalse(index.search(self.root, "email"))
            with self.assertRaises(Error):
                index.verify(self.root)

    def test_worker_mismatches_hold_document(self):
        save(self.root, worker.PIN, canonical(self.record))
        for bad in [dict(input="wrong"), dict(pages=[]), dict(tools={}), dict(warnings=[42])]:
            with patch.object(worker, "run", return_value=dict(self.response, **bad)):
                with self.assertRaises(Error):
                    self.call("stage", {"source": "example"})
                self.assertEqual("blocked", self.call("library", {})["documents"][0]["state"])
        save(self.root, worker.PIN, canonical(dict(self.record, sources={})))
        with self.assertRaises(Error):
            worker.pinned(self.root)
