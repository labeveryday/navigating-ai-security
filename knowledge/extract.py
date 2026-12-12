"""Bounded PDF checks and page-preserving draft extraction."""
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from .common import MAX_TEXT, Error, require, sha

TOOLS = ("pdfinfo", "pdfdetach", "pdftotext")
WORKER = Path(__file__).with_name("_isolate.py")
FLAGS = {
    "instruction-example": r"(?i)ignore (?:all |the )?(?:previous|prior|above)|system prompt|override instructions",
    "sensitive-pattern": r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|-----BEGIN .*PRIVATE KEY-----|\b(?:\d[ -]?){15,19}\b",
    "invisible-text": r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]",
    "table-review": r"(?m)^\s*(?:Table [0-9]|Figure [0-9])",
}


def toolchain():
    files = [WORKER, *(Path("/usr/bin") / name for name in TOOLS)]
    require(sys.platform == "linux" and all(p.is_file() for p in files), "missing-isolation-or-parser")
    return {f.name: sha(f.read_bytes()) for f in [*files, Path(__file__)]}


def invoke(directory, name, *args, worker=WORKER):
    # The parser sees only a fixed name and an isolated byte snapshot.
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            result = subprocess.run(
                [sys.executable, "-IB", str(worker), "/usr/bin/" + name, *args],
                cwd=directory, env={}, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                timeout=20, check=False,  # Translate isolation and parser failures separately.
            )
        except subprocess.TimeoutExpired as exc:
            raise Error("parser-timeout") from exc
        require(result.returncode != 125, "isolation-unavailable")
        require(result.returncode == 0, "parser-failed-" + name)
        require(out.tell() < MAX_TEXT and err.tell() < MAX_TEXT, "parser-output-limit")
        out.seek(0)
        err.seek(0)
        warnings = err.read()
        require(b"Syntax Error" not in warnings, "pdf-syntax-error")
        try:
            return out.read().decode("utf8"), bool(warnings)
        except UnicodeError as exc:
            raise Error("invalid-text-encoding") from exc


def inspect(data, *, worker=WORKER):
    require(data.startswith(b"%PDF-") and b"%%EOF" in data[-1024:], "invalid-pdf-envelope")
    require(not re.search(rb"/(?:S\s*/(?:JavaScript|Launch|SubmitForm|ImportData|GoToR)\b|RichMedia\b|AA\s*<<|OpenAction\s*<<)",
                          data), "active-content")
    warnings = []
    if re.search(rb"/(?:JavaScript|JS|XFA|AA|Launch)\b", data):
        warnings.append("check-possible-control-names")
    if b"/OpenAction" in data:
        warnings.append("inspect-open-action")
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / "source.pdf").write_bytes(data)
        info, warn = invoke(work, "pdfinfo", "source.pdf", worker=worker)
        count = re.search(r"^Pages:\s+(\d+)\s*$", info, re.MULTILINE)
        require(count and 0 < int(count[1]) <= 500, "invalid-page-count")
        for field in ("Encrypted", "JavaScript"):
            require(re.search(rf"^{field}:\s+no\s*$", info, re.MULTILINE), "unsafe-" + field.lower())
        require(re.search(r"^Form:\s+none\s*$", info, re.MULTILINE), "interactive-form")
        scripts, _ = invoke(work, "pdfinfo", "-js", "source.pdf", worker=worker)
        require(not scripts.strip(), "embedded-script")
        listing, warn2 = invoke(work, "pdfdetach", "-list", "source.pdf", worker=worker)
        require(listing.strip() == "0 embedded files", "embedded-attachment")
        text, warn3 = invoke(work, "pdftotext", "-layout", "-enc", "UTF-8", "source.pdf", "-", worker=worker)
        if warn or warn2 or warn3:
            warnings.append("parser-warning")
    pages = text.removesuffix("\f").split("\f")
    require(len(pages) == int(count[1]), "page-coverage-mismatch")
    require(any(p.strip() for p in pages), "needs-ocr")
    return pages, warnings


def plain(text):
    return "".join(c for c in text if c in "\n\t" or unicodedata.category(c)[0] != "C")


def tokens(text):
    return set(re.findall(r"[a-z0-9]{4,}", text.lower()))


def describe(pages, existing):
    old_words = tokens(existing) if existing else set()
    entries, lines = [], ["# Local review draft", ""]
    for page, raw in enumerate(pages, 1):
        text = plain(raw).strip()
        # Screen the original and the whitespace-normalized form used by retrieval.
        # Control removal can join a split address or reveal an instruction.
        normalized = " ".join(text.split())
        flags = [key for key, pattern in FLAGS.items()
                 if re.search(pattern, raw) or re.search(pattern, normalized)]
        if len(text) < 60 or text.count("\ufffd") > 3:
            flags.append("check-ocr-or-figure")
        words = tokens(text)
        overlap = round(len(words & old_words) / len(words), 3) if existing and words else None
        if overlap is not None and overlap < 0.60:
            flags.append("check-existing-extract")
        if "sensitive-pattern" in flags:
            text = "[Page withheld pending sensitive data review]"
        # Render all PDF text as indented code. Never interpret embedded Markdown.
        lines.extend([f"## PDF page {page}", ""])
        entries.append({"page": page, "line": len(lines) + 1, "flags": flags,
                        "word_overlap": overlap, "characters": len(text),
                        "heading_hint": text.split("\n")[0].strip()[:120]})
        lines.extend("    " + s for s in text.splitlines())
        lines.append("")
    return entries, ("\n".join(lines) + "\n").encode()
