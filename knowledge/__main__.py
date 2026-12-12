"""Run with python3 -B -m knowledge from the project root."""
import argparse
import json
import os
import sqlite3
import sys
from datetime import date

from .common import ROOT, Error
from .embeddings import DEFAULT_MODEL
from .inventory import audit, enforce, register


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="command", required=True)
    p = actions.add_parser("serve", help="open a private workspace on the loopback interface")
    p.add_argument("--port", type=int, default=8765)
    p = actions.add_parser("audit", help="inspect manual downloads and extracts read-only")
    p.add_argument("--strict", action="store_true", help="also fail on unknown origin or missing mapping")
    p.add_argument("--json", action="store_true")
    p = actions.add_parser("register", help="record a new manual download as unreviewed")
    p.add_argument("file")
    for option in ("id", "title", "publisher", "edition", "license"):
        p.add_argument("--" + option, required=True)
    p = actions.add_parser("stage", help="inspect in isolation and prepare a local review")
    p.add_argument("--docker", action="store_true", help="use the locally pinned Linux worker")
    inputs = p.add_mutually_exclusive_group(required=True)
    inputs.add_argument("file", nargs="?")
    inputs.add_argument("--all", action="store_true")
    p = actions.add_parser("status", help="show the latest review revision and flags for each source")
    p.add_argument("--json", action="store_true")
    p = actions.add_parser("review", help="prepare an unsigned owner decision after reviewing staged data")
    p.add_argument("revision")
    p.add_argument("--use", required=True, choices=("search", "study", "reference"))
    p.add_argument("--evidence", required=True, help="origin, quality, rights and findings disposition")
    p.add_argument("--until", type=date.fromisoformat, required=True)
    p.add_argument("--exclude", type=int, nargs="*", default=[])
    for action, help_text in (("approve", "verify an externally signed review"),
                              ("revoke", "block a revision and rebuild")):
        actions.add_parser(action, help=help_text).add_argument("revision")
    p = actions.add_parser("build", help="build the approved local search index")
    p.add_argument("--fresh", action="store_true",
                   help="recreate the keyword database from signed reviews, discarding cached embeddings")
    p = actions.add_parser("embed", help="index approved PDF passages using a local Ollama embedding model")
    p.add_argument("--model", default=os.environ.get("EMBED_MODEL") or DEFAULT_MODEL)
    p.add_argument("--study", action="store_true", help="also embed approved study-only material")
    actions.add_parser("pin-worker", help="test and pin the locally built PDF worker image")
    actions.add_parser("verify", help="verify inventory, published revisions and index offline")
    for action in ("search", "ask"):
        p = actions.add_parser(action, help="query approved evidence or the built-in teaching demo")
        p.add_argument("question")
        p.add_argument("--demo", action="store_true", help="only search synthetic teaching notes")
        p.add_argument("--study", action="store_true", help="include study-only examples")
        p.add_argument("--semantic", action="store_true", help="rank approved PDF passages via local Ollama")
        if action == "ask":
            p.add_argument("--model", help="opt in to a local-only Ollama model on 127.0.0.1:11434")
            p.add_argument("--design", action="store_true")
    return cli


def main(args, root=ROOT):
    if args.command == "serve":
        from .web import serve
        serve(root, args.port)
    elif args.command == "audit":
        report = audit(root)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print("{pdfs} PDFs | {extracts} extracts | {mapped} mapped | {pending} need extraction".format(**report))
            for row in report["documents"]:
                print(ascii(row["pdf"]), "→", ascii(row["extract"]),
                      ", ".join(row["issues"]) or "matched", "•", row["next"])
            for orphan in report["orphans"]:
                print("orphan", ascii(orphan))
            print("Register new files, reconcile changes, then stage for review. Inventory does not grant access.")
        enforce(report, args.strict)
    elif args.command == "register":
        print("Registered unreviewed digest", register(root, args))
    elif args.command == "pin-worker":
        from .docker_worker import pin
        print("Verified local PDF worker", pin(root))
    elif args.command == "embed":
        from .index import build, embedding_status
        build(root, embedding_model=args.model, study=args.study)
        info = embedding_status(root)
        print(f"{info['count']} embeddings · {info['model']} · {info['dimensions']} dimensions")
    elif args.command in ("search", "ask"):
        from .assistant import answer
        print(answer(root, args.question, demo=args.demo, study=args.study, semantic=args.semantic,
                     model=getattr(args, "model", None), design=getattr(args, "design", False)))
    else:
        from .pipeline import run
        run(root, args)


if __name__ == "__main__":
    try:
        main(parser().parse_args())
    except (Error, ValueError, OSError, sqlite3.Error, ImportError) as error:
        sys.exit("Stopped: " + (str(error) if isinstance(error, Error) else type(error).__name__))
