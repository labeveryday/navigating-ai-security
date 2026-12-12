"""Local storage primitives. Never interpret paths supplied by a PDF."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = Path(".knowledge")
SOURCES = ("docs/sources", "inbox")
EXTRACTS = "docs/extracted"
CATALOG = "knowledge/catalog.json"
MAX_PDF = 40 << 20
MAX_TEXT = 16 << 20
HEX = r"[0-9a-f]{64}"
FILE = r"[a-zA-Z0-9][a-zA-Z0-9_.() -]{0,180}"


class Error(Exception):
    """A safe, operator-facing diagnostic."""


def require(condition, message):
    if not condition:
        raise Error(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def unique(items):
        require(len(items) == len(dict(items)), "duplicate JSON key")
        return dict(items)

    def reject(_):
        raise Error("invalid JSON number")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject)
    except (ValueError, RecursionError) as exc:
        raise Error("invalid UTF-8 JSON") from exc


def checked(root, rel):
    parts = Path(rel).parts
    require(parts and not Path(rel).is_absolute() and ".." not in parts, "unsafe path")
    path = root
    for part in parts:
        path = path / part
        require(not path.is_symlink(), "symlink rejected")
    return path


def source_path(rel, extract=False):
    require(isinstance(rel, str), "invalid path")
    parents = (EXTRACTS,) if extract else SOURCES
    parent, _, name = rel.rpartition("/")
    suffix = ".md" if extract else ".pdf"
    require(parent in parents and re.fullmatch(FILE, name)
            and name.lower().endswith(suffix), "use a simple filename directly under an intake directory")
    return rel


def read(root, rel, limit=MAX_TEXT):
    path = checked(root, rel)
    require(stat.S_ISREG(path.lstat().st_mode), "expected a regular file")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        mode = os.fstat(fd)
        require(stat.S_ISREG(mode.st_mode) and mode.st_nlink == 1, "links or special files rejected")
        require(mode.st_size <= limit, "size budget exceeded")
        data = handle.read(limit + 1)
        require(len(data) <= limit, "size budget exceeded")
        return data


def save(root, rel, data):
    path = checked(root, rel)
    if Path(rel).parts[0] == str(STATE):
        private_directory(root)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        try:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
            os.replace(temp.name, path)
        finally:
            Path(temp.name).unlink(missing_ok=True)


def private_directory(root):
    directory = checked(root, STATE)
    directory.mkdir(mode=0o700, exist_ok=True)
    require(directory.stat().st_uid == os.geteuid(), "local state belongs to another user")
    directory.chmod(0o700)
