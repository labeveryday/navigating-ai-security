"""Image entry point. One isolated, offline container handles one stdin snapshot."""
import json
import os
import resource
import sys
from pathlib import Path

# -I ignores cwd and user packages. The image contains only this fixed source tree.
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from knowledge import _isolate, extract
from knowledge.common import MAX_PDF, Error, require, sha


def isolation():
    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
    require(os.geteuid() == 65532 and int(status["CapEff"], 16) == 0
            and status["NoNewPrivs"].strip() == "1" and status["Seccomp"].strip() == "2"
            and os.statvfs("/").f_flag & os.ST_RDONLY
            and set(os.listdir("/sys/class/net")) == {"lo"}, "isolation-unavailable")


def child():
    # Docker's read-only image, separate mount namespace and absence of host mounts
    # provide the file boundary on Docker Desktop, including kernels without Landlock.
    # Keep the same syscall filter and parser budgets as the native Linux worker.
    binary, *args = sys.argv[1:]
    require(binary in {"/usr/bin/" + n for n in extract.TOOLS}, "unknown-tool")
    for limit, value in ((resource.RLIMIT_CORE, 0), (resource.RLIMIT_CPU, 12),
                         (resource.RLIMIT_AS, 512 << 20), (resource.RLIMIT_FSIZE, 16 << 20),
                         (resource.RLIMIT_NOFILE, 64)):
        resource.setrlimit(limit, (value, value))
    _isolate.restrict_calls()
    os.execve(binary, [binary, *args], {"LANG": "C", "LC_ALL": "C"})


def process(data):
    tools = extract.toolchain()
    tools["docker_entry.py"] = sha(Path(__file__).read_bytes())
    # Only this container's subprocess uses the Docker-specific launcher.
    require(len(data) <= MAX_PDF, "size budget exceeded")
    native = extract.WORKER
    try:
        extract.WORKER = Path(__file__).resolve()
        pages, warnings = extract.inspect(data)
    finally:
        extract.WORKER = native
    return {"tools": tools, "input": sha(data), "pages": pages, "warnings": warnings}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            child()
        except Exception:
            sys.exit(125)
    try:
        isolation()
        output = process(sys.stdin.buffer.read(MAX_PDF + 1))
    except Error as exc:
        output = {"error": str(exc)}
    print(json.dumps(output, ensure_ascii=False))
