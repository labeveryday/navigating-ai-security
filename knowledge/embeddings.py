"""Local Ollama embeddings and a disposable cosine index in the existing SQLite cache."""
import http.client
import json
import math
import re
import struct

from .common import HEX, Error, canonical, parse, require, sha
from .extract import FLAGS

DEFAULT_MODEL = "embeddinggemma"
BATCH = 16
MAX_DIM = 8192
MAX_INPUT = 32000
MIN_SCORE = 0.30
OFFLINE = "Ollama is unavailable on 127.0.0.1:11434. Start Ollama or use keyword search."
DRIFT = "The embedding model changed. Rebuild embeddings before searching."


def request(endpoint, payload=None):
    # Fixed numeric loopback only. No proxy, redirect, remote fallback or model download.
    conn = None
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=90)
        body = json.dumps(payload).encode() if payload is not None else None
        conn.request("POST" if body else "GET", endpoint, body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        require(response.status == 200, "Ollama rejected the request. Check the local embedding model and its context size.")
        limit = 4 << 20
        raw = response.read(limit + 1)
        require(len(raw) <= limit, "Oversized Ollama response.")
        data = parse(raw)
        require(type(data) is dict and "error" not in data, "Invalid Ollama response.")
        return data
    except (OSError, http.client.HTTPException) as exc:
        raise Error(OFFLINE) from exc
    finally:
        if conn is not None:
            conn.close()


def name(value):
    require(type(value) is str and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/-]{0,99}(:[a-zA-Z0-9._-]{1,64})?", value)
            and "cloud" not in value.lower() and ".." not in value and "//" not in value,
            "Choose an installed local embedding model.")
    return value if ":" in value else value + ":latest"


def identity(model):
    models = request("/api/tags").get("models")
    require(type(models) is list, "Invalid Ollama model list.")
    found = [item for item in models if type(item) is dict and model in (item.get("name"), item.get("model"))]
    require(len(found) == 1, "Embedding model not installed. Check ollama list and use its exact local name.")
    digest = found[0].get("digest")
    require(type(digest) is str and re.fullmatch(HEX, digest), "Missing local model digest.")
    info = request("/api/show", {"model": model})
    require(not any(item.get(k) for item in (found[0], info) for k in ("remote_host", "remote_model")),
            "Remote embedding models are disabled.")
    caps = info.get("capabilities")
    require(type(caps) is list and "embedding" in caps, "Choose a local model with embedding capability.")
    return digest


def normalized(vector, dim=None):
    require(type(vector) is list and 1 <= len(vector) <= MAX_DIM and dim in (None, len(vector)),
            "Invalid embedding dimensions.")
    require(all(type(n) in (int, float) and -1e20 < n < 1e20 for n in vector),
            "Invalid embedding values.")
    length = math.sqrt(sum(n*n for n in vector))
    require(length > 0 and math.isfinite(length), "Empty embedding.")
    return [n / length for n in vector]


def embed(model, texts, dim=None):
    require(1 <= len(texts) <= BATCH and all(0 < len(s) <= MAX_INPUT for s in texts),
            "Embedding input exceeds the local limit.")
    require(not any(re.search(FLAGS["sensitive-pattern"], s) for s in texts),
            "Sensitive input withheld from the embedding model.")
    data = request("/api/embed", {"model": model, "input": texts, "truncate": False})
    vectors = data.get("embeddings")
    require(name(data.get("model")) == model and type(vectors) is list and len(vectors) == len(texts),
            "Ollama returned the wrong model or batch size.")
    result = []
    for vector in vectors:
        result.append(normalized(vector, dim))
        dim = len(result[-1])
    return result


def metadata(db):
    if not db.execute("select 1 from sqlite_master where type='table' and name='embedding_config'").fetchone():
        return None
    items = db.execute("select model, digest, dim, study from embedding_config").fetchall()
    if not items:
        return None
    require(len(items) == 1, "Ambiguous embedding configuration.")
    model, digest, dim, study = items[0]
    require(name(model) == model and type(digest) is str and re.fullmatch(HEX, digest)
            and type(dim) is int and 1 <= dim <= MAX_DIM and study in (0, 1),
            "Invalid embedding configuration.")
    return {"model": model, "digest": digest, "dimensions": dim, "study": bool(study)}


def checksum(config, key, content, blob):
    return sha(canonical([config["model"], config["digest"], key, content]) + blob)


def unpack(config, key, content, blob, check):
    dim = config["dimensions"]
    require(type(blob) is bytes and len(blob) == dim * 4 and check == checksum(config, key, content, blob),
            "Damaged embedding. Rebuild embeddings.")
    vector = struct.unpack(f"<{dim}f", blob)
    require(math.isclose(sum(n*n for n in vector), 1, abs_tol=1e-5), "Invalid stored vector.")
    return vector


def eligible(rows, study):
    return {key: sha(row["text"].encode()) for key, row in rows.items() if study or not row["study"]}


def sync(db, rows, model=None, study=False, *, authorize):
    """Only an explicit embedding build contacts Ollama. All builds prune unavailable rows."""
    old = metadata(db)
    if not old and model is None:
        return 0
    db.execute("create table if not exists embedding_config (model text, digest text, dim integer, study integer)")
    db.execute("create table if not exists embeddings (id text primary key, content text, vector blob, checksum text)")
    if model is not None:
        model = name(model)
        wanted = eligible(rows, study)
        require(wanted, "Approve at least one searchable passage before creating embeddings.")
        digest = identity(model)
        same = old and (model, digest) == (old["model"], old["digest"])
    else:
        wanted = eligible(rows, old["study"])
        same = True

    keep = set()
    removed = []
    for key, content, blob, check in db.execute("select id, content, vector, checksum from embeddings"):
        if same and key in wanted and wanted[key] == content:
            try:
                unpack(old, key, content, blob, check)
                keep.add(key)
                continue
            except Error:
                pass
        removed.append((key,))
    db.executemany("delete from embeddings where id=?", removed)
    if model is None:
        return len(removed)

    pending = [key for key in wanted if key not in keep]
    dim = old["dimensions"] if same else None
    config = {"model": model, "digest": digest}
    for offset in range(0, len(pending), BATCH):
        keys = pending[offset:offset+BATCH]
        if offset:
            require(identity(model) == digest, DRIFT)
        authorize(keys)
        vectors = embed(model, [rows[key]["text"] for key in keys], dim)
        dim = len(vectors[0])
        for key, vector in zip(keys, vectors, strict=True):
            blob = struct.pack(f"<{dim}f", *vector)
            content = wanted[key]
            db.execute("insert into embeddings values (?,?,?,?)",
                       (key, content, blob, checksum(config, key, content, blob)))
    require(identity(model) == digest, DRIFT)
    db.execute("delete from embedding_config")
    db.execute("insert into embedding_config values (?,?,?,?)", (model, digest, dim, int(study)))
    return len(pending) + len(removed)


def vectors(db, rows, config, *, strict):
    allowed = eligible(rows, config["study"])
    for key, content, blob, check in db.execute("select id, content, vector, checksum from embeddings"):
        if key not in allowed or allowed[key] != content:
            require(not strict, "Stale embedding. Rebuild the index.")
            continue
        yield key, unpack(config, key, content, blob, check)


def verify(db, rows):
    config = metadata(db)
    if config:
        for _ in vectors(db, rows, config, strict=True):
            pass


def rank(db, rows, question, study):
    config = metadata(db)
    require(config, "Create embeddings in Library first, or use keyword search.")
    require(not study or config["study"], "Rebuild embeddings with study pages enabled.")
    model, digest = config["model"], config["digest"]
    if not study:
        rows = {key: row for key, row in rows.items() if not row["study"]}
    if not rows:
        return []
    stored = dict(db.execute("select id, content from embeddings"))
    require(all(stored.get(key) == content for key, content in eligible(rows, study).items()),
            "Some approved passages need embeddings. Update embeddings in Library or use keyword search.")
    require(not re.search(FLAGS["sensitive-pattern"], question), "Sensitive query withheld.")
    require(identity(model) == digest, DRIFT)
    target, = embed(model, [question], config["dimensions"])
    require(identity(model) == digest, DRIFT)
    scores = []
    for key, vector in vectors(db, rows, config, strict=False):
        score = sum(x*y for x, y in zip(target, vector, strict=True))
        if score >= MIN_SCORE:
            scores.append((score, key))
    return sorted(scores, reverse=True)
