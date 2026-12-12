"""Host side of Docker PDF intake. No bind mounts or container access at query time."""
import io
import os
import re
import subprocess
import tarfile
import tempfile

from . import extract
from .common import (
    HEX,
    ROOT,
    STATE,
    Error,
    canonical,
    checked,
    parse,
    read,
    require,
    save,
    sha,
)

PIN = STATE / "pdf-worker.json"
TAG = "fieldbook-pdf:local"
SCRIPTS = ("__init__.py", "_isolate.py", "common.py", "extract.py", "docker_entry.py")
MISSING = "Start Docker Desktop and run make pdf-worker to prepare the PDF worker."


def files():
    return {n: read(ROOT, "knowledge/" + n) for n in (*SCRIPTS, "worker.Dockerfile", "docker_worker.py")}


def context():
    # Send only the recipe and code. Never send the checkout, .knowledge, PDFs or home directory.
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode="w") as archive:
        for n, data in files().items():
            if n == "docker_worker.py":
                continue
            info = tarfile.TarInfo("Dockerfile" if n == "worker.Dockerfile" else "knowledge/" + n)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return payload.getvalue()


def docker():
    # Refuse remote Docker contexts, even when configured via the environment.
    host = os.environ.get("DOCKER_HOST")
    if not host:
        try:
            host = subprocess.check_output(
                ["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
                stderr=subprocess.DEVNULL, timeout=10, text=True).strip()
        except (OSError, subprocess.SubprocessError) as exc:
            raise Error(MISSING) from exc
    require(host.startswith("unix:///") and host.isprintable(), "Select a local Docker Unix socket.")
    return ["docker", "--host", host]


def run(image, data):
    require(type(image) is str and re.fullmatch("sha256:" + HEX, image), "Invalid worker image ID.")
    # Docker may otherwise populate proxy credentials from its client configuration.
    proxies = ("HTTP_PROXY", "HTTPS_PROXY", "FTP_PROXY", "ALL_PROXY", "NO_PROXY")
    args = docker() + [
        "run", "--rm", "--interactive", "--pull=never", "--network=none", "--read-only",
        "--cap-drop=ALL", "--user=65532:65532", "--security-opt=no-new-privileges=true",
        "--memory=768m", "--cpus=1", "--pids-limit=32", "--log-driver=none",
        *(f"--env={name}=" for key in proxies for name in (key, key.lower())),
        "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=128m,mode=1777", image,
    ]
    with tempfile.TemporaryFile() as out:
        try:
            subprocess.run(args, input=data, stdout=out, stderr=subprocess.DEVNULL,
                           check=True, timeout=130)
        except subprocess.TimeoutExpired as exc:
            raise Error("Docker PDF worker timeout.") from exc
        except (OSError, subprocess.SubprocessError) as exc:
            raise Error(MISSING) from exc
        require(0 < out.tell() <= 36 << 20, "Invalid worker response size.")
        out.seek(0)
        result = parse(out.read())
    require(type(result) is dict, "Invalid worker response.")
    if "error" in result:
        reason = result["error"]
        require(type(reason) is str and re.fullmatch("[a-z0-9 -]{1,100}", reason), "PDF worker failed.")
        raise Error(reason)
    return result


def validate(record):
    scripts = {n: sha(raw) for n, raw in files().items()}
    require(type(record) is dict and record.get("sources") == scripts
            and type(record.get("image")) is str and re.fullmatch("sha256:" + HEX, record["image"]),
            "PDF worker changed. Review the change and run make pdf-worker again.")
    probes = record.get("tools")
    required = {"_isolate.py", "extract.py", "docker_entry.py"}
    require(type(probes) is dict and set(probes) == required | set(extract.TOOLS)
            and all(probes[n] == scripts[n] for n in required)
            and all(type(v) is str and re.fullmatch(HEX, v) for v in probes.values()),
            "Unexpected Docker parser fingerprints.")
    return record


def pinned(root):
    require(checked(root, PIN).is_file(), MISSING)
    return validate(parse(read(root, PIN, 8192)))


def synthetic_pdf():
    # A single page of public test text, generated entirely in memory.
    stream = b"BT /F1 12 Tf 30 500 Td (Sample inbox policy for the fictional classroom. Only summarize the selected email.) Tj ET"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>"),
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    data = b"%PDF-1.4\n"
    offsets = []
    for n, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data += b"%d 0 obj\n" % n + obj + b"\nendobj\n"
    xref = len(data)
    data += b"xref\n0 6\n0000000000 65535 f \n"
    data += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    return data + b"trailer << /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % xref


def pin(root):
    """Explicit provisioning only. No build or image pull is exposed to the browser."""
    command = docker()
    try:
        subprocess.run(command + ["build", "--tag", TAG, "-"], input=context(), check=True, timeout=900)
        image = subprocess.check_output(command + ["image", "inspect", "--format", "{{.Id}}", TAG],
                                        text=True, timeout=15).strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise Error("Could not build the local PDF worker. Check Docker Desktop and its build output.") from exc
    sample = synthetic_pdf()
    probe = run(image, sample)
    require(probe.get("input") == sha(sample) and type(probe.get("pages")) is list
            and len(probe["pages"]) == 1 and type(probe["pages"][0]) is str
            and "Sample inbox policy" in probe["pages"][0],
            "Worker failed its synthetic PDF check.")
    record = validate({"image": image, "sources": {n: sha(raw) for n, raw in files().items()},
                       "tools": probe.get("tools")})
    save(root, PIN, canonical(record))
    return image


def inspect(root, data):
    record = pinned(root)
    response = run(record["image"], data)
    pages, warnings = response.get("pages"), response.get("warnings")
    require(response.get("input") == sha(data) and response.get("tools") == record["tools"],
            "Worker input or toolchain changed.")
    require(type(pages) is list and 1 <= len(pages) <= 500 and all(type(p) is str for p in pages)
            and sum(len(p.encode()) for p in pages) <= 16 << 20 and any(p.strip() for p in pages)
            and type(warnings) is list and len(warnings) <= 10
            and all(type(w) is str and len(w) <= 100 for w in warnings),
            "Invalid PDF worker output.")
    return {"docker": record}, pages, warnings
