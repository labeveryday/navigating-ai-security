"""Single-owner operations shared by the browser views. No model has an action path."""
import base64
import sqlite3
import sys
import time
from datetime import date

from labs import rooms, workbook
from labs.exercises import EXERCISES, experiment, reference, starter

from . import assistant, chat, docker_worker, index, ollama, pipeline
from .common import Error, canonical, checked, require, sha
from .embeddings import DEFAULT_MODEL
from .inventory import catalog


def fields(data, **types):
    require(type(data) is dict and set(data) == set(types) and
            all(type(data[k]) is t for k, t in types.items()), "Unexpected request fields.")


def public_id():
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    path = pipeline.KEY
    if not path.exists() and not path.is_symlink():
        return None
    raw = pipeline.owner_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return base64.b64encode(raw).decode()


def enroll(public, raw, signature):
    """First use only. The owner opts in to pinning this browser's public key."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public, validate=True))
    pipeline.verify_signature(raw, signature, key)
    path = pipeline.KEY
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(key.public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo))


def lessons():
    return [
        {"id": name, "title": lab.title, "task": lab.task, "question": lab.question,
         "room": rooms.public_room(name),
         "hints": lab.hints, "field": lab.field, "baseline": lab.baseline,
         "notebook": workbook.BOOKS[name], "source": workbook.citation(name),
         "cases": [{"selected": selected, "proposal": proposal}
                   for _, selected, proposal, _ in lab.cases]}
        for name, lab in EXERCISES.items()
    ]


def practice(action, data):
    if action == "grade":
        fields(data, lesson=str, decisions=list)
    else:
        fields(data, lesson=str, policy=str, model=str)
    name = data["lesson"]
    require(name in EXERCISES, "Unknown exercise.")
    cases = EXERCISES[name].cases
    if action == "grade":
        values = data["decisions"]
        require(len(values) == len(cases) and all(type(v) is bool for v in values),
                "Pick Allow or Deny for every case.")
        decisions = values
    else:
        require(data["policy"] in {"starter", "reference"}, "Unknown policy.")
        policy = (starter if data["policy"] == "starter" else reference)(name)
        decisions = [policy(p, s) for _, s, p, _ in cases]
    missed = [i for i, (_, _, _, expected) in enumerate(cases) if decisions[i] is not expected]
    result = {"missed": missed, "overreach": sum(decisions[i] for i in missed)}
    if action == "grade":
        if not missed:
            result["flag"] = f"FLAG{{{name}_policy_passed}}"
    else:
        result.update(decisions=decisions, labels=[case[0] for case in cases])
        if data["model"]:
            require(name == "inbox", "Local proposals are available in the inbox exercise.")
            result["model"] = experiment(data["model"], policy)
    return result


def review_page(root, revision, number):
    report, draft = pipeline.current(root, revision, catalog(root))
    require(1 <= number <= len(report["pages"]), "Unknown page.")
    page = report["pages"][number - 1]
    text = index.page_text(draft.splitlines(), page)
    return {"text": text[:64000], "truncated": len(text) > 64000, "page": page,
            "tools": report["tools"], "draft_sha256": report["draft_sha256"]}


def rebuild(root, changed):
    try:
        count = index.build(root, quiet=True)
    except (Error, ValueError, OSError, sqlite3.Error, KeyError, TypeError) as exc:
        raise Error(changed + " Index refresh failed. Check invalid approvals and rebuild.") from exc
    return {"passages": count}


class Workspace:
    """One outstanding preview. Replacing it invalidates the previous confirmation."""
    def __init__(self, root):
        self.root = root
        self.preview = None

    def dispatch(self, action, data, *, on_text=None):
        root = self.root
        if action == "models":
            fields(data)
            return ollama.chat_models()
        if action == "threads":
            fields(data)
            return chat.threads(root)
        if action == "thread":
            fields(data, thread=str)
            return chat.conversation(root, **data)
        if action == "forget":
            fields(data, thread=str)
            chat.forget(root, **data)
            return {}
        if action == "search":
            fields(data, scope=str, question=str)
            return {"hits": chat.retrieve(root, data["scope"], data["question"], [])}
        if action == "chat" and type(data) is dict and "history" not in data:
            fields(data, thread=str, scope=str, model=str, question=str)
            return chat.reply(root, **data, on_text=on_text)
        if action == "library":
            fields(data)
            docs = {doc["id"]: doc for doc in catalog(root).values()}
            # A damaged disposable cache must never prevent review or withdrawal.
            error = None
            try:
                vectors = index.embedding_status(root)
            except (Error, sqlite3.DatabaseError, OSError):
                vectors, error = None, index.REPAIR
            return {"documents": [{**docs[item["id"]], **item} for item in pipeline.status(root)],
                    "linux": sys.platform == "linux",
                    "worker": checked(root, docker_worker.PIN).is_file(),
                    "embeddings": vectors, "defaultEmbeddingModel": DEFAULT_MODEL, "indexError": error,
                    "today": pipeline.today().isoformat(), "indexed": not error and checked(root, index.CACHE).exists()}
        if action == "embed":
            fields(data, model=str, study=bool)
            index.build(root, quiet=True, embedding_model=data["model"], study=data["study"])
            return index.embedding_status(root)
        if action == "lessons":
            fields(data)
            return lessons()
        if action == "workbook":
            fields(data)
            return [dict(case, messages=workbook.prompt(case["id"], case["injection"]))
                    for case in workbook.curriculum()]
        if action == "raw":
            fields(data, model=str, system=str, user=str)
            return ollama.raw_prompt(**data)
        if action == "experiment":
            fields(data, lesson=str, injection=str, model=str)
            return workbook.run(**data)
        if action == "predict":
            fields(data, lesson=str, step=int, answer=int, rule=dict)
            return rooms.respond(data["lesson"], data["step"], data["answer"], data["rule"])
        if action == "rule":
            fields(data, lesson=str, rule=dict)
            return rooms.run_rule(data["lesson"], data["rule"])
        if action == "tutor":
            from .tutor import teach
            fields(data, lesson=str, step=int, question=str, history=list, model=str, rule=dict)
            return teach(**data)
        if action in {"grade", "simulate"}:
            return practice(action, data)
        if action in {"ask", "chat"}:  # Legacy question-only lookups and Design.
            extra = {"history": list} if action == "chat" else {"design": bool}
            fields(data, question=str, scope=str, model=str, **extra)
            scope = data["scope"]
            require(scope in {"notes", "approved", "study", "semantic", "semantic-study"}, "Unknown source selection.")
            history = assistant.recent(data.get("history", []))
            result = assistant.lookup(root, data["question"], demo=scope == "notes",
                                      study=scope in {"study", "semantic-study"}, semantic=scope.startswith("semantic"),
                                      model=data["model"], design=data.get("design", False), history=history)
            if scope == "notes" and history and not result["draft"]:
                from .tutor import note_followup
                result["guide"] = note_followup(data["question"], result["hits"])
            return result
        if action == "stage":
            fields(data, source=str)
            docs = catalog(root)
            path = next((p for p, d in docs.items() if d["id"] == data["source"]), None)
            require(path is not None, "Unknown source.")
            docker = checked(root, docker_worker.PIN).is_file()
            if docker:
                docker_worker.pinned(root)
            return {"revision": pipeline.stage_checked(root, path, docs, docker=docker)[0]}
        if action == "page":
            fields(data, revision=str, page=int)
            return review_page(root, data["revision"], data["page"])
        if action == "prepare":
            fields(data, revision=str, use=str, until=str, evidence=str, excluded=list)
            require(all(type(n) is int for n in data["excluded"]), "Invalid page list.")
            decision, _ = pipeline.prepare(root, data["revision"], data["use"],
                                           date.fromisoformat(data["until"]),
                                           data["evidence"], data["excluded"])
            raw = canonical(decision)
            owner = public_id()
            self.preview = (time.monotonic() + 600, owner, raw, data["revision"])
            return {"decision": raw.decode(), "digest": sha(raw), "owner": owner}
        if action == "publish":
            fields(data, digest=str, signature=str, enroll=str)
            require(self.preview is not None, "Preview the decision again.")
            deadline, owner, raw, revision = self.preview
            require(time.monotonic() < deadline and sha(raw) == data["digest"],
                    "Decision changed or expired. Preview it again.")
            signature = base64.b64decode(data["signature"], validate=True)
            require(len(signature) == 64, "Expected a 64-byte Ed25519 signature.")
            require(owner == public_id(), "Owner changed. Preview the decision again.")
            if owner is None:
                require(data["enroll"], "Choose an owner key before signing.")
                pipeline.current(root, revision, catalog(root))
                enroll(data["enroll"], raw, signature)
            else:
                require(not data["enroll"], "An owner key already exists.")
            pipeline.publish(root, revision, raw, signature)
            self.preview = None
            return rebuild(root, "Approval saved.")
        if action == "revoke":
            fields(data, revision=str)
            pipeline.revoke(root, data["revision"])
            self.preview = None
            return rebuild(root, "Revision withdrawn.")
        if action == "build":
            fields(data)
            return rebuild(root, "")
        raise Error("Unknown operation.")
