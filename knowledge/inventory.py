"""Compare expected versions with disk. Audit never creates state or runs a parser."""
import re
from collections import defaultdict
from pathlib import Path

from .common import (
    CATALOG,
    EXTRACTS,
    MAX_PDF,
    SOURCES,
    Error,
    canonical,
    checked,
    parse,
    read,
    require,
    save,
    sha,
    source_path,
)


def catalog(root):
    from jsonschema import Draft202012Validator

    data = parse(read(root, CATALOG))
    schema = parse(read(root, "knowledge/catalog.schema.json"))
    errors = Draft202012Validator(schema).iter_errors(data)
    first = next(errors, None)
    if first:
        raise Error("invalid catalog at " + first.json_path)
    rows = data["documents"]
    for field in ("id", "pdf", "sha256", "extract"):
        values = [doc[field] for doc in rows if doc[field] is not None]
        require(len(values) == len(set(values)), "duplicate catalog " + field)
    for doc in rows:
        source_path(doc["pdf"])
        if doc["extract"]:
            source_path(doc["extract"], True)
        require(bool(doc["extract"]) == bool(doc["extract_sha256"]), "extract mapping incomplete")
        if doc["acquired"]:
            from datetime import date
            try:
                date.fromisoformat(doc["acquired"])
            except ValueError as exc:
                raise Error("invalid acquisition date") from exc
    return {doc["pdf"]: doc for doc in rows}


def files(root, directory, suffix):
    base = checked(root, directory)
    if base.exists():
        require(base.is_dir(), "intake root must be a directory")
        for f in sorted(base.iterdir()):
            if f.suffix.lower() == suffix:
                yield f"{directory}/{f.name}"


def fingerprint(root, rel, extract=False):
    data = read(root, source_path(rel, extract), MAX_PDF if not extract else 16 << 20)
    require(bool(data), "empty file")
    return sha(data)


def audit(root):
    docs = catalog(root)
    pdfs = {p for folder in SOURCES for p in files(root, folder, ".pdf")}
    extracts = set(files(root, EXTRACTS, ".md"))
    orphans = sorted(extracts - {d["extract"] for d in docs.values()})
    rows, digests = [], defaultdict(list)
    for path in sorted(pdfs | docs.keys()):
        doc = docs.get(path)
        item = {"pdf": path, "id": doc and doc["id"], "sha256": None,
                "extract": doc and doc["extract"], "issues": []}
        issues = item["issues"]
        if path not in pdfs:
            issues.append("missing-pdf")
        else:
            try:
                digest = fingerprint(root, path)
                item["sha256"] = digest
                digests[digest].append(path)
                if doc and digest != doc["sha256"]:
                    issues.append("changed-pdf")
            except (Error, OSError):
                issues.append("unsafe-pdf")
        if not doc:
            issues.append("unregistered")
        if not doc or not doc["origin"]:
            issues.append("unknown-origin")
        if not item["extract"]:
            issues.append("needs-extraction")
        elif item["extract"] not in extracts:
            issues.append("missing-extract")
        else:
            try:
                if fingerprint(root, item["extract"], True) != doc["extract_sha256"]:
                    issues.append("changed-extract")
                else:
                    raw = read(root, item["extract"])[:2048].decode("utf8", errors="ignore")
                    if Path(path).name not in raw:
                        issues.append("source-note-mismatch")
            except (Error, OSError):
                issues.append("unsafe-extract")
        rows.append(item)
    for item in rows:
        if len(digests.get(item["sha256"], [])) > 1:
            item["issues"].append("duplicate")
        flags = set(item["issues"]) - {"unknown-origin", "needs-extraction"}
        if flags == {"unregistered"}:
            item["next"] = "register"
        elif flags:
            item["next"] = "reconcile"
        else:
            item["next"] = "stage for review"
    return {"pdfs": len(pdfs), "extracts": len(extracts),
            "mapped": sum(bool(r["extract"]) and r["extract"] in extracts for r in rows),
            "pending": sum("needs-extraction" in r["issues"] for r in rows),
            "orphans": orphans, "documents": rows}


def enforce(report, strict=False):
    allowed = set() if strict else {"unknown-origin", "needs-extraction"}
    require(not report["orphans"] and all(set(r["issues"]) <= allowed for r in report["documents"]),
            "inventory has unresolved findings")


def register(root, args):
    path = source_path(args.file)
    docs = catalog(root)
    digest = fingerprint(root, path)
    require(path not in docs and all(digest != d["sha256"] and args.id != d["id"]
                                      for d in docs.values()), "duplicate source, path or ID")
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,79}", args.id), "invalid source ID")
    info = {k: getattr(args, k) for k in ("title", "edition", "publisher", "license")}
    require(all(v.strip() and v.isprintable() and len(v) <= 200 for v in info.values()),
            "empty or invalid metadata")
    docs[path] = {**info, "id": args.id, "pdf": path, "sha256": digest, "method": "manual",
                  "acquired": None, "origin": None, "extract": None, "extract_sha256": None,
                  "classification": "unreviewed"}
    save(root, CATALOG, canonical({"version": 1, "documents": list(docs.values())}))
    return digest
