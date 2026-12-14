"""An independent teaching collection. Only these exact Markdown editions ship with Chat."""
import re
import sqlite3
from contextlib import closing
from functools import lru_cache

from .common import EXTRACTS, read, sha
from .extract import FLAGS
from .index import query

# Deliberately separate from catalog registration and the owner's signed PDF collection.
GUIDES = {
    "owasp-llm-top-10-2025.md": ("OWASP · Top 10 for LLM Applications (2025)",
        "898bba71e405fe7e3a15813ed46f2cc07b2af61da2d9af5306e2e4a04dc1fb66"),
    "owasp-asi-top-10.md": ("OWASP · Top 10 for Agentic Applications (2026)",
        "4d67a992f3fd99d3c1f66ea2436649a3496d4a5d7e26c192f825e4779bcc0cd9"),
    "owasp-securing-agentic-v2.md": ("OWASP · Securing Agentic Applications v2",
        "2f171f191d07c85ba7d4c6875e71b68445bee672d4c8898d78a186fe7a6e18f7"),
    "owasp-mcp-server-security.md": ("OWASP · Secure MCP Server Development",
        "5a2a04d0a7de08a3cb2e776905d734f2fb47da24ec7ad9f654c04bab9f733085"),
    "genai-data-security-best-practices.md": ("OWASP · GenAI Data Security Best Practices, Part 3",
        "7ba4bbe266fd2bd2789ff5cc278dfd660f0d2aabf305b666c311eab772efa096"),
    "owasp-genai-red-teaming-manual.md": ("OWASP · GenAI Red Teaming Manual",
        "86f07a211a0af9a11ba7e3e94dce687f0c7bb42af58f51f9a29f82b684b788b9"),
    "ucf-controls-001-042.md": ("Credo AI · Unified Control Framework",
        "7560d62025ba252c0f4fbf86388997bf63870bae962b233f8a5efe3680702c56"),
}

FILLER = frozenset("tell please explain about know more give would could happen happened example examples"
                   " mean means keep show like make look help compare walk through first second answer".split())


@lru_cache(maxsize=len(GUIDES))
def passages(file, raw):
    title, digest = GUIDES[file]
    lines = raw.decode().splitlines()
    section = ""
    chapter = ""
    rows = {}
    start = 0
    while start < len(lines):
        heading = lines[start]
        if heading.startswith("## "):
            chapter = heading[3:][:100]
        if heading.startswith("#"):
            section = heading.lstrip("# ")[:160]
            if heading.startswith("###") and chapter:
                section = chapter+" · "+section
        end = start + 1
        size = len(lines[start])
        while end < len(lines) and not lines[end].startswith("#") and size + len(lines[end]) < 1150:
            size += 1 + len(lines[end])
            end += 1
        value = "\n".join(lines[start:end]).strip()
        references = re.search(r"(?i)\b(references|reference links|table of contents|bibliography)\b", section)
        if (not references and 50 <= len(value) <= 1800 and not re.search(FLAGS["sensitive-pattern"], value)
                and not re.search(FLAGS["invisible-text"], value)):
            key = sha(f"{digest}/{start}/{end}".encode())
            rows[key] = dict(id=key, title=title, source=file, section=section, line=start + 1,
                             end=end, text=value, trust="Untrusted")
        start = end
    return rows


def collection(root):
    rows = {}
    for file, (_, digest) in GUIDES.items():
        try:
            raw = read(root, f"{EXTRACTS}/{file}", 1 << 20)
        except FileNotFoundError:
            continue
        if sha(raw) == digest:
            rows.update(passages(file, raw))
    return rows


def search(rows, question):
    match = " OR ".join(t for t in query(question).split(" OR ") if t.strip('"') not in FILLER)
    if not match:
        return []
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("create virtual table guides using fts5(id unindexed, section, body, tokenize='porter unicode61')")
        db.executemany("insert into guides values (?,?,?)",
                       ((k, v["section"] + (" " + v["title"] if "case" in v else ""), v["text"])
                        for k, v in rows.items()))
        ranked = db.execute("select id from guides where guides match ? order by bm25(guides, 0, 4, 1)", (match,))
        hits, sections = [], set()
        for (key,) in ranked:
            item = rows[key]
            loc = item["source"], item["section"]
            if loc not in sections:
                sections.add(loc)
                hits.append(item)
            if len(hits) == 5:
                break
    return hits
