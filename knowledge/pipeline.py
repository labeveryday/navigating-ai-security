"""Separate untrusted extraction, owner decisions, and publication."""
import base64
import json
import re
from datetime import UTC, date, datetime
from pathlib import Path

from . import extract
from .common import (
    HEX,
    MAX_PDF,
    STATE,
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
from .inventory import audit, catalog, enforce

POLICY = "local-library-v1"
KEY = Path.home() / ".config/navigating-ai-security/owner.pem"


def today():
    return datetime.now(UTC).date()


def stage_dir(revision):
    require(isinstance(revision, str) and re.fullmatch(HEX, revision), "expected the complete revision digest")
    return STATE / "staged" / revision


def latest_path(doc):
    return STATE / "latest" / (doc["id"] + ".json")


def snapshot(root, path, docs):
    path = source_path(path)
    require(path in docs, "register this local PDF first")
    doc = docs[path]
    data = read(root, path, MAX_PDF)
    require(sha(data) == doc["sha256"], "changed-pdf")
    old = b""
    if doc["extract"]:
        old = read(root, source_path(doc["extract"], True))
        require(sha(old) == doc["extract_sha256"], "changed-extract")
    return doc, data, old


def stage_checked(root, path, docs, *, docker=False):
    """Close the previous publication on any failed staging attempt."""
    try:
        return stage(root, path, docs, docker=docker)
    except (Error, OSError, UnicodeError) as exc:
        reason = str(exc) if isinstance(exc, Error) else "unreadable-source-or-tool"
        result = {"file": path, "status": "blocked", "reason": reason}
        save(root, STATE / "quarantine" / (sha(canonical(result)) + ".json"), canonical(result))
        if path in docs:
            save(root, latest_path(docs[path]), canonical(result))
        raise Error(reason) from exc


def stage(root, path, docs, *, docker=False):
    doc, data, old = snapshot(root, path, docs)
    if docker:
        from . import docker_worker
        tools, pages, warnings = docker_worker.inspect(root, data)
    else:
        tools = extract.toolchain()
        pages, warnings = extract.inspect(data)
    entries, preview = extract.describe(pages, old.decode("utf-8"))
    require(len(preview) < 16 << 20, "draft-too-large")
    receipt = {
        "policy": POLICY, "document": doc, "tools": tools,
        "settings": "poppler-layout-utf8-v1", "warnings": warnings,
        "pages": entries, "draft_sha256": sha(preview),
    }
    raw = canonical(receipt)
    revision = sha(raw)
    where = stage_dir(revision)
    save(root, where / "draft.md", preview)
    save(root, where / "report.json", raw)
    save(root, latest_path(doc), canonical({"revision": revision}))
    return revision, receipt


def current(root, revision, docs):
    where = stage_dir(revision)
    require(not checked(root, STATE / "revoked" / revision).exists(), "revoked")
    raw = read(root, where / "report.json")
    require(sha(raw) == revision, "review record changed")
    report = parse(raw)
    if "docker" in report["tools"]:
        from .docker_worker import pinned
        tools = {"docker": pinned(root)}
    else:
        tools = extract.toolchain()
    require(report["policy"] == POLICY and report["tools"] == tools,
            "policy or parser changed, stage again")
    doc, _, _ = snapshot(root, report["document"]["pdf"], docs)
    require(report["document"] == doc, "catalog metadata changed")
    latest = parse(read(root, latest_path(doc)))
    require(latest == {"revision": revision}, "superseded or blocked revision")
    draft = read(root, where / "draft.md")
    require(sha(draft) == report["draft_sha256"], "draft changed")
    return report, draft.decode("utf8")


def provenance(doc, revision, when, until):
    return {
        "record_version": "1.0", "asset_type": "rag_document", "asset_id": revision,
        "source_id": doc["id"], "author": doc["publisher"], "timestamp": when,
        "last_verified_at": when, "trust_level": "Untrusted", "tenant_scope": "local-owner",
        "integrity_hash": "sha256:" + doc["sha256"],
        "approval_ttl_expires_at": until + "T00:00:00Z",
        "related_control_ids": ["CONTROL-010", "CONTROL-020", "CONTROL-039"],
    }


def validate(decision, revision, report):
    from jsonschema import Draft202012Validator

    require(type(decision) is dict and set(decision) == {
        "purpose", "revision", "reviewed", "until", "use", "evidence", "provenance", "excluded"
    }, "unexpected approval fields")
    require(decision["revision"] == revision and decision["purpose"] == POLICY,
            "signature does not cover this revision")
    require(decision["use"] in ("search", "study", "reference"), "invalid use")
    require(isinstance(decision["evidence"], str) and decision["evidence"].isprintable()
            and 10 <= len(decision["evidence"].strip()) <= 500,
            "document origin evidence, permission and review findings")
    require(not re.search(extract.FLAGS["sensitive-pattern"], decision["evidence"]),
            "Remove sensitive information from the review note.")
    start = date.fromisoformat(decision["reviewed"])
    end = date.fromisoformat(decision["until"])
    require(start <= today() < end and (end - start).days <= 365, "invalid or expired approval")
    doc = report["document"]
    require(doc["classification"] != "restricted" or decision["use"] == "reference",
            "restricted sources must remain reference only")
    record = decision["provenance"]
    when = datetime.fromisoformat(record["timestamp"])
    require(when.tzinfo == UTC and when.date() == start
            and record == provenance(doc, revision, record["timestamp"], end.isoformat()),
            "invalid document provenance")
    path = Path(__file__).resolve().parents[1] / "templates/provenance-record.schema.json"
    require(Draft202012Validator(parse(path.read_bytes())).is_valid(record), "invalid provenance schema")
    pages = report["pages"]
    excluded = decision["excluded"]
    require(type(excluded) is list and all(type(n) is int and 1 <= n <= len(pages) for n in excluded)
            and excluded == sorted(set(excluded)), "invalid page exclusion")
    for page in pages:
        if "sensitive-pattern" in page["flags"] and decision["use"] != "reference":
            require(page["page"] in excluded, "exclude sensitive pages before publication")


def prepare(root, revision, use, until, evidence, exclude):
    report, _ = current(root, revision, catalog(root))
    now = datetime.now(UTC)
    decision = {
        "purpose": POLICY, "revision": revision, "reviewed": now.date().isoformat(),
        "until": until.isoformat(), "use": use, "evidence": evidence,
        "provenance": provenance(report["document"], revision, now.isoformat(), until.isoformat()),
        "excluded": sorted(set(exclude)),
    }
    validate(decision, revision, report)
    require(len(canonical(decision)) <= 4096, "decision too large, shorten review note")
    return decision, report


def review(root, args):
    decision, report = prepare(root, args.revision, args.use, args.until, args.evidence, args.exclude)
    target = stage_dir(args.revision) / "decision.json"
    save(root, target, canonical(decision))
    print("Unsigned review for", report["document"]["id"], "at", target)
    print("Allowed use", args.use, "until", args.until, "excluding pages", decision["excluded"])
    print("Flags", report["warnings"], "page checks",
          {p["page"]: p["flags"] for p in report["pages"] if p["flags"]})
    print("Check the report, draft and decision. Have the owner sign the exact decision bytes.")


def owner_key():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives.serialization import load_pem_public_key

    require(KEY.is_file() and not KEY.is_symlink(), "trusted owner public key unavailable")
    key = load_pem_public_key(KEY.read_bytes())
    require(isinstance(key, Ed25519PublicKey), "expected Ed25519 public key")
    return key


def verify_signature(data, signature, key=None):
    from cryptography.exceptions import InvalidSignature

    if key is None:
        key = owner_key()
    try:
        key.verify(signature, data)
    except InvalidSignature as exc:
        raise Error("invalid owner signature") from exc


def approval_path(revision):
    stage_dir(revision)
    return STATE / "approvals" / (revision + ".json")


def approve(root, revision):
    where = stage_dir(revision)
    raw = read(root, where / "decision.json", 4096)
    publish(root, revision, raw, read(root, where / "decision.sig", 64))
    print("Verified signed approval. Run build to refresh the local index.")


def publish(root, revision, raw, signature):
    decision = parse(raw)
    require(raw == canonical(decision), "noncanonical approval")
    verify_signature(raw, signature)
    report, _ = current(root, revision, catalog(root))
    validate(decision, revision, report)
    record = {"decision": decision, "signature": base64.b64encode(signature).decode()}
    save(root, approval_path(revision), canonical(record))


def revoke(root, revision):
    require(checked(root, approval_path(revision)).exists(), "no such approval")
    save(root, STATE / "revoked" / revision, canonical({"revoked": today().isoformat()}))


def published(root, *, strict=True):
    docs = catalog(root)
    directory = checked(root, STATE / "approvals")
    for record in sorted(directory.glob("*.json")):
        revision = record.stem
        try:
            stage_dir(revision)
            if checked(root, STATE / "revoked" / revision).exists():
                continue
            report, draft = current(root, revision, docs)
            decision = signed_decision(root, revision, report)
        except (KeyError, ValueError, TypeError, IndexError, OSError, Error) as exc:
            if strict:
                raise Error(f"approval unavailable for {revision!a}. Review or revoke it.") from exc
            continue
        if decision["use"] != "reference":
            yield decision, report, draft


def signed_decision(root, revision, report):
    signed = parse(read(root, approval_path(revision), 8192))
    require(type(signed) is dict and set(signed) == {"decision", "signature"}, "invalid approval record")
    decision = signed["decision"]
    verify_signature(canonical(decision), base64.b64decode(signed["signature"], validate=True))
    validate(decision, revision, report)
    return decision


def status(root):
    """Revalidate the latest revision. A pointer by itself never authorizes access."""
    docs = catalog(root)
    for doc in docs.values():
        item = {"id": doc["id"], "state": "unstaged"}
        try:
            path = latest_path(doc)
            if checked(root, path).exists():
                latest = parse(read(root, path))
                if "reason" in latest:
                    item.update(state="blocked", reason=latest["reason"])
                else:
                    rev = latest["revision"]
                    where = stage_dir(rev)
                    item.update(revision=rev)
                    if checked(root, STATE / "revoked" / rev).exists():
                        item.update(state="revoked", revision=rev)
                    else:
                        report, _ = current(root, rev, docs)
                        require(report["document"] == doc, "wrong source")
                        item.update(state="pending", report=str(where / "report.json"),
                                    pages=len(report["pages"]), warnings=report["warnings"],
                                    flags={p["page"]: p["flags"] for p in report["pages"] if p["flags"]})
                        if checked(root, approval_path(rev)).exists():
                            item["signed"] = True
                            decision = signed_decision(root, rev, report)
                            item.update(state="approved-" + decision["use"], until=decision["until"],
                                        excluded=decision["excluded"])
        except (KeyError, ValueError, TypeError, IndexError, OSError, Error):
            item.update(state="invalid", reason="check inputs, parser fingerprints and decision")
        yield item


def run(root, args):
    from .index import build, verify

    if args.command == "status":
        items = list(status(root))
        if args.json:
            print(json.dumps(items, indent=2))
        else:
            for item in items:
                print(item["id"], item["state"], ascii(item["reason"]) if "reason" in item else "")
                if "report" in item:
                    print("  ", item["report"])
                    print("  ", item["pages"], "pages • flagged", list(item["flags"]),
                          "• warnings", item["warnings"])
    elif args.command == "stage":
        docs = catalog(root)
        docker = getattr(args, "docker", False)
        if docker:
            from .docker_worker import pinned
            pinned(root)
        blocked = 0
        for path in docs if args.all else [args.file]:
            try:
                revision, receipt = stage_checked(root, path, docs, docker=docker)
            except Error as exc:
                print("BLOCKED", ascii(path), str(exc))
                blocked += 1
                continue
            flagged = sum(bool(page["flags"]) for page in receipt["pages"])
            print("REVIEW", docs[path]["id"], revision, len(receipt["pages"]), "pages,",
                  flagged, "flagged", ", ".join(receipt["warnings"]))
        require(not blocked, f"{blocked} source(s) held. See .knowledge/quarantine/")
    elif args.command == "review":
        review(root, args)
    elif args.command == "approve":
        approve(root, args.revision)
    elif args.command == "revoke":
        revoke(root, args.revision)
        build(root)
    elif args.command == "build":
        build(root, fresh=args.fresh)
    elif args.command == "verify":
        enforce(audit(root))
        verify(root)
