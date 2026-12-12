"""A disposable SQLite cache for keyword and semantic retrieval of approved passages."""
import json
import os
import re
import sqlite3
import tempfile
from contextlib import closing

from . import embeddings, pipeline
from .common import STATE, Error, checked, private_directory, require, sha
from .inventory import catalog
from .pipeline import published, stage_dir

CACHE = STATE / "index.sqlite3"
REPAIR = "The local search index is unreadable. Run make rebuild, then recreate any embeddings."
STOP_WORDS = frozenset({
    "what", "where", "when", "which", "with", "this", "will", "that", "have", "from", "then", "does",
    "about", "would", "should", "why", "who", "how", "can", "for", "the", "and", "are", "you", "use",
    "could", "into", "they", "her", "his", "our",
})


def page_text(lines, page):
    start = page["line"] - 1
    require(lines[start - 2] == f"## PDF page {page['page']}", "invalid page pointer")
    body = []
    for line in lines[start:]:
        if not line.startswith("    "):
            break
        body.append(line[4:])
    text = "\n".join(body)
    require(len(text) == page["characters"], "incomplete draft page")
    return text


def passages(decision, report, draft):
    doc = report["document"]
    revision = decision["revision"]
    lines = draft.splitlines()
    for page in report["pages"]:
        n = page["page"]
        if n in decision["excluded"]:
            continue
        study = decision["use"] == "study" or bool(
            {"invisible-text", "instruction-example"} & set(page["flags"]))
        text = page_text(lines, page)
        # Overlap the windows for sentences and tables that straddle a boundary.
        words = text.split()
        for offset in range(0, len(words), 160):
            value = " ".join(words[offset:offset + 200])
            key = sha(f"{revision}/{n}/{offset}".encode())
            yield key, {
                "id": key, "revision": revision, "source": doc["id"], "title": doc["title"],
                "edition": doc["edition"], "pdf": doc["pdf"], "page": n,
                "heading_hint": page["heading_hint"], "study": study,
                "line": page["line"], "draft": str(stage_dir(revision) / "draft.md"),
                "trust": "Untrusted", "text": value,
            }
            if offset + 200 >= len(words):
                break


def evidence(root, strict=True):
    rows = {}
    for signed, report, draft in published(root, strict=strict):
        rows.update(passages(signed, report, draft))
    return rows


def authorize_batch(root, rows, keys):
    """Only re-read the revisions about to be sent, even during a long build."""
    docs = catalog(root)
    selected = {key: rows[key] for key in keys}
    current = {}
    for revision in {row["revision"] for row in selected.values()}:
        report, draft = pipeline.current(root, revision, docs)
        decision = pipeline.signed_decision(root, revision, report)
        if decision["use"] != "reference":
            current.update((k, r) for k, r in passages(decision, report, draft) if k in selected)
    require(current == selected, "Approvals changed during embedding. Please rebuild.")


def current_hits(root, hits):
    """Resolve previously selected evidence again without rerunning a model or changing rank."""
    rows = evidence(root, strict=False)
    return [hit for hit in hits if rows.get(hit["id"]) == {
        k: v for k, v in hit.items() if k != "similarity"
    }]


def connect(path):
    db = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    db.execute("pragma trusted_schema=off")
    db.execute("pragma query_only=on")
    return db


def contents(db):
    entries = dict(db.execute("select id, body from passages"))
    require(len(entries) == db.execute("select count(*) from passages").fetchone()[0], REPAIR)
    return entries


def check(db, rows):
    require(db.execute("pragma quick_check").fetchone() == ("ok",), "invalid cache")
    require(contents(db) == {k: r["text"] for k, r in rows.items()}, "stale index; rebuild")
    embeddings.verify(db, rows)


def build(root, *, quiet=False, embedding_model=None, study=False, fresh=False):
    require(not study or embedding_model is not None, "Choose an embedding model for study pages.")
    rows = evidence(root)
    path = checked(root, CACHE)
    private_directory(root)
    with tempfile.TemporaryDirectory(dir=path.parent) as work:
        staged = os.path.join(work, "new.sqlite3")
        with closing(sqlite3.connect(staged)) as db:
            db.execute("pragma trusted_schema=off")
            if path.exists() and not fresh:
                with closing(connect(path)) as old:
                    old.backup(db)
            else:
                db.execute("create virtual table passages using fts5(id unindexed, body)")
            before = contents(db)
            stale = [key for key, text in before.items() if key not in rows or rows[key]["text"] != text]
            additions = [(k, r["text"]) for k, r in rows.items() if before.get(k) != r["text"]]
            if stale:
                db.executemany("delete from passages where id=?", ((k,) for k in stale))
            db.executemany("insert into passages values (?, ?)", additions)
            vector_changes = embeddings.sync(db, rows, embedding_model, study,
                                             authorize=lambda keys: authorize_batch(root, rows, keys))
            db.execute("insert into passages(passages) values ('integrity-check')")
            db.commit()
            if stale or vector_changes:
                db.execute("vacuum")
            check(db, rows)
        if fresh or additions or stale or vector_changes or embedding_model is not None or not path.exists():
            require(evidence(root) == rows, "Approvals changed during indexing. Please rebuild.")
            os.chmod(staged, 0o600)
            os.replace(staged, path)
    if not quiet:
        print(f"{len(rows)} approved passages ({len(additions)} added, {len(stale)} removed)")
    return len(rows)


def embedding_status(root):
    path = checked(root, CACHE)
    if not path.exists():
        return None
    with closing(connect(path)) as db:
        db.execute("select id, body from passages limit 0")
        config = embeddings.metadata(db)
        if not config:
            return None
        rows = evidence(root, strict=False)
        allowed = embeddings.eligible(rows, config["study"])
        count = sum(1 for k, content in db.execute("select id, content from embeddings")
                    if k in allowed and allowed[k] == content)
        return dict(config, count=count, eligible=len(allowed))


def verify(root):
    rows = evidence(root)
    path = checked(root, CACHE)
    if path.exists():
        with closing(connect(path)) as db:
            check(db, rows)
    else:
        require(not rows, "missing index; run build")
    print(f"Inventory and publication consistent. {len(rows)} authorized passages.")


def query(text):
    require(1 <= len(text.strip()) <= 500 and text.isprintable(), "use a single 1–500 character question")
    terms = [s for s in re.findall(r"[a-z0-9]{3,40}", text.lower()) if s not in STOP_WORDS]
    return " OR ".join('"' + term + '"' for term in dict.fromkeys(terms[:24]))


def ranked(db, rows, question, study=False):
    match = query(question)
    if not match:
        return []
    hits = []
    seen = set()
    # Never trust cache content or citations. Resolve IDs against signed, current bytes.
    allowed = [key for key, row in rows.items() if study or not row["study"]]
    sql = ("select id from passages where passages match ? "
           "and id in (select value from json_each(?)) order by rank")
    for (key,) in db.execute(sql, (match, json.dumps(allowed))):
        item = rows.get(key)
        if not item or (item["study"] and not study):
            continue
        loc = (item["source"], item["page"])
        if loc not in seen:
            hits.append(item)
            seen.add(loc)
        if len(hits) == 5:
            break
    return hits


def search(root, question, study=False, *, semantic=False):
    query(question)
    path = checked(root, CACHE)
    if not path.exists():
        return []
    rows = evidence(root, strict=False)
    if not rows:
        return []
    try:
        with closing(connect(path)) as db:
            if not semantic:
                return ranked(db, rows, question, study)
            scores = embeddings.rank(db, rows, question, study)
    except sqlite3.DatabaseError as exc:
        raise Error(REPAIR) from exc
    # A slow embedding call can overlap withdrawal, expiry or changes to a document.
    current = evidence(root, strict=False)
    hits = []
    seen = set()
    for score, key in scores:
        item = current.get(key)
        if not item or item != rows[key] or (item["study"] and not study):
            continue
        loc = (item["source"], item["page"])
        if loc not in seen:
            hits.append(dict(item, similarity=round(score, 4)))
            seen.add(loc)
        if len(hits) == 5:
            break
    return hits
