# From a manual download to a cited answer

Run from the project root. The library starts empty. [Practice labs](../labs/README.md) and the teaching demo work immediately, without access to staged files or a model.

## Environment

- Use Python 3.11+ with SQLite FTS5 and JSON support. Run `make setup` for the app, tests, JupyterLab and a Python kernel, or `make setup-core` for the app and tests only. Both create a local `.venv` if needed, update its pip, install dependencies, run `pip check` and test a teaching-note query. The first install needs access to your Python package index or a local wheel cache. No command installs a model.
- [Core dependencies](../requirements.txt) cover inventory validation, Ed25519 verification and the UCF tests. The [notebook requirements](../requirements-notebooks.txt) include the core requirements. The manifests pin direct dependencies. Pip resolves transitive dependencies for your platform. Rerun setup after pulling dependency updates. If you use a different interpreter for setup, choose it before the first run, for example `make setup PYTHON=python3.12`.
- Ollama runs separately on the same computer. The built-in HTTP client uses `127.0.0.1:11434` for optional chat and embeddings. Start Ollama, run `ollama list` and choose installed local models. The client checks installed names and model capabilities with `/api/tags` and `/api/show` before sending text. Chat uses the OpenAI-compatible completions endpoint. A server exposing only `/v1` cannot pass the local Ollama checks. Verify local processing and logging before sending content. No API key or Python Ollama package is required.
- **Apple silicon Mac** users can run [PDF checks in Docker](#docker-pdf-worker). Install Docker Desktop and start it for staging. Approval, storage, search and notebooks run directly on the host. Without the worker, a fresh Mac can browse the catalog and use the teaching notes and simulations.
- Check your Python architecture with `python3 -c "import platform; print(platform.machine())"`. On Apple silicon, choose an `arm64` interpreter before creating `.venv`. The signing dependency [removed support for Intel macOS](https://cryptography.io/en/49.0.0/changelog/). On an **Intel Mac**, use Linux for the full installation. You can still try `make demo` with Python 3.11+ and SQLite FTS5 on the Mac. The Docker PDF worker handles parsing only.
- **Native Linux** staging requires an unprivileged x86-64 or AArch64 account, Landlock ABI 3+, libseccomp and Poppler's `pdfinfo`, `pdfdetach` and `pdftotext` in `/usr/bin`. Missing isolation or a failed parser blocks the file. Linux can also use the Docker path.
- Run `make check` after setup. The tests use temporary synthetic documents and an in-memory test signer. The real sandbox test runs on unprivileged Linux with Poppler installed. If Node is available, Make also checks browser JavaScript syntax. The suite needs no signing keys, Jupyter, model or network access.
- Use a trusted checkout under a private local account. The pilot is for one owner and public teaching content. Review code before executing it. The [assurance review](ASSURANCE.md) covers the limits.

### Without Make

From the repository root, run the following commands. Substitute `requirements.txt` for a smaller installation without notebooks.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip --require-virtualenv install --only-binary=:all: pip==26.3.1
python -m pip install -r requirements-notebooks.txt
python -m pip check
python -B -m knowledge serve
```

In a second terminal, use `source .venv/bin/activate` followed by `JUPYTER_PREFER_ENV_PATH=1 python -m jupyterlab --ServerApp.ip=127.0.0.1 --MappingKernelManager.transport_encryption=auto labs/01-inbox.ipynb` to open the first notebook. For the direct `python3` commands below, activate the environment with `source .venv/bin/activate` in each terminal. Make targets select `.venv/bin/python` automatically when present.

## Browser workflow

Run `make app` or `python3 -B -m knowledge serve`. Open the private link in the terminal. Use one tab on the same computer. Keep the link out of chat, logs and screenshots. It grants access to review drafts and library actions until you stop the process with Ctrl+C. If you restart, use the new link. The default address is `127.0.0.1:8765`. Use `--port` if needed, keeping the same port for future browser signing.

**Learn** opens a [guided path](../labs/README.md#take-the-guided-path). The tutor offers authored hints, examples and short explanations offline. Choose **Chat model off** to connect an existing local Ollama model for open-ended questions. The tutor uses the current fictional exercise, your rule choices where relevant and built-in notes. It has no access to drafts or PDF search.

The browser stores the active room, step, rule choices and earned room flags in local storage for this origin. Reloading clears tutor and chat messages, model settings and independent challenge results. **Replay room** starts that exercise again and retains its earned flag. The room tutor and Chat each keep up to twelve exchanges in memory. Follow-ups can use up to three recent questions in the same room or source scope and model setting. The app excludes prior answers and old excerpts from new model requests.

### Use the reference library

1. **Ask** a starter question in **Chat** using **Teaching notes**. These seven notes have file and line pointers. Short follow-ups can use a previous question to find the topic again. PDF searches always check approvals afresh.
2. **Review** one registered PDF under **Library → Open review**. If needed, run checks. Compare the draft to an independently viewed copy. Check the beginning, middle, end, gold page numbers, provenance, tables and use rights. Exclude unsuitable pages. Leave the review pending if you cannot verify the source. See [staging details](#2-stage-and-inspect).
3. **Preview** the allowed use, expiry, exclusions and your review note. The default is 90 days. You can change it to any future UTC date within 365 days. Check the digest and exact decision before signing. A preview expires after ten minutes or when replaced. A preview alone gives no access.
4. **Sign** with one of the options below. To [search by meaning](#semantic-search), tick **Create embeddings after approval** and confirm your local embedding model before signing. Publication rechecks the decision and refreshes the keyword index first. If this refresh fails, correct invalid records and use **Rebuild index**. If embedding fails, the approval and keyword index remain available.
5. **Ask** using **Ask approved PDFs** for keywords or **Ask by meaning** for semantic search. Open a citation to inspect the page. To draft an answer from those passages, click **Chat model off** and choose a local chat model. Withdrawal permanently blocks the exact revision.

### Choose how to sign

- **Browser signing** is optional. On first approval, **Set up browser key and approve** generates a non-exportable Ed25519 signing key in the browser profile and creates the public verification file at `~/.config/navigating-ai-security/owner.pem`. This requires Web Crypto Ed25519 and IndexedDB. The app will never overwrite an existing public key. Use a stable, private browser profile. Clearing site data or using a temporary profile can strand the key. A different browser or port cannot use that key. Only run trusted software on this origin.
- **Separate signing** is available with an existing owner public key. Configure it before the first approval using the [external signing instructions](#3-review-and-sign-outside-the-importer). The browser offers a decision download and accepts only a detached 64-byte signature. Never upload a signing key. Prefer this option for an independently managed or backed-up signing identity.

If a browser signing key is lost, current signatures still verify against the existing public key. Replacing that public key invalidates all earlier approvals. Plan a deliberate review and reapproval before rotating it. Keep the verification file and withdrawal records when backing up the library.

### Practice and design

**Design** creates a checklist from the selected architecture and declared capabilities. The goal field drives evidence lookup. The downloaded Markdown includes source pointers when available. Treat the checklist as a review starting point. **Labs** compares deterministic policy simulations. The optional model experiment sends one fictional inbox task. **Challenges** uses the same expected decisions and reports unsafe allows and unnecessary denials. Flags are learning feedback. They confer no access.

## Terminal workflow

## 1. Check the inventory

```sh
python3 -B -m knowledge audit
python3 -B -m knowledge audit --json
```

The [catalog](catalog.json) records the manually acquired PDFs, file hashes, metadata and explicit links to legacy Markdown. Acquisition dates and original download URLs remain unknown unless documented. A digest detects later changes. Verify publisher identity separately with reliable origin evidence or a documented comparison. Record known information in the catalog before staging.

The audit reports missing, changed, duplicate, unregistered and unsafe files or orphaned extracts. It exits nonzero for discrepancies. Add `--strict` to also fail on unknown origins and missing extract mappings. Inventory gives no document permission to enter retrieval.

For a new download, put the file directly under `inbox/`. Replace the following example with your real metadata.

```sh
python3 -B -m knowledge register inbox/example.pdf --id example-v1 \
  --title "Example title" --publisher "Example publisher" --edition "1" --license "Review required"
```

Registration updates the tracked catalog, so review its metadata before committing. Intake bytes stay local. For shared sources confirm redistribution rights first, then use the final file path in `docs/sources/`, update the catalog and stage again. Avoid two copies. Give changed editions a distinct ID and file. Revoke the previous publication before replacing its bytes. Investigate digest mismatches before updating any expected hash.

## 2. Stage and inspect

### Docker PDF worker

Start Docker Desktop with a local Unix socket. From the checkout, run

```sh
make pdf-worker
make ingest
make app
```

The first command builds the [worker image](worker.Dockerfile) from an allowlist of code files. Building can download Debian and parser packages. It runs a synthetic one-page check, then saves the image ID, code hashes and parser fingerprints in `.knowledge/pdf-worker.json`. The browser cannot build images. For the same steps without Make, use `python3 -B -m knowledge pin-worker`, `python3 -B -m knowledge stage --docker --all` and `python3 -B -m knowledge serve`.

`make ingest` stages the whole catalog for review. To try one file, skip this command and use **Library → Open review → Run checks** after pinning the worker. Each container receives one PDF on standard input. It runs as a non-root user with a read-only image, temporary storage, no network and no repository mount. The container filesystem and a seccomp filter provide isolation on Docker Desktop. Native Linux uses Landlock and seccomp.

After staging, searches verify the saved fingerprints and signed reviews offline. You can quit Docker Desktop. Keep the same worker pin for the life of the reviews. Rebuilding with different code, parser binaries or a new image ID invalidates the old revisions. Before a planned change, note the approved revision IDs with `python3 -B -m knowledge status --json`. Withdraw superseded revisions, stage and review again. A withdrawal permanently blocks that exact revision.

### Native Linux worker

```sh
python3 -B -m knowledge stage docs/sources/A-Practical-Guide-for-Secure-MCP-Server-Development.v.1.0.pdf
python3 -B -m knowledge stage --all
python3 -B -m knowledge status
```

Each successful line prints the revision digest. The batch continues after a failed file and returns nonzero if anything is held. The importer blocks PDFs with embedded files without opening the attachments.

The [GenAI Red Teaming Manual](../docs/sources/GenAI-Red-Teaming-Manual-no-attachments.pdf) is a local derivative. A separate offline inspection identified the original eight attachments as MathML equations. Rebuilding with `pdftocairo -pdf -origpagesizes` removed the attachments, links and accessibility tags. The extracted words matched in order on all 144 pages when whitespace was ignored. The original manual had SHA-256 `c4d313858d5f59ee73960569ba646da5b4135281f8ec651620a516d23cc60861`. The catalog records the current derivative's digest. It requires the same owner review as other sources.

| Local artifact under `.knowledge/` | How to use it |
|---|---|
| `latest/*.json` | The status command resolves the latest attempt for each catalog ID. A failed restage blocks the previous revision immediately. Use `status --json` for page-level flags and full revision IDs. |
| `quarantine/*.json` | Read the failure code and resolve the source or environment issue before staging again. |
| `staged/<revision>/report.json` | Inspect digests, parser fingerprints, warnings, page numbers, line offsets, heading hints and flags. |
| `staged/<revision>/draft.md` | Compare the indented text against a PDF in an isolated reader. Numbering starts at the first physical PDF page. |
| `approvals/` and `revoked/` | Keep signed decisions and revocation markers independent of search cache backups. |
| `index.sqlite3` | Rebuildable search cache. The local artifacts above are all ignored by Git. |

Review the beginning, middle and end, every flagged page, and any essential tables and diagrams. The overlap metric compares page vocabulary with the whole legacy extract. It cannot verify order, numerical values or page fidelity. Heading hints may be running headers. No OCR is attempted. Exclude any page that fails review. The original extracts stay intact. Page-numbered drafts remain local, including drafts for the three PDFs without legacy Markdown.

The screen checks the PDF envelope, form and encryption indicators, scripts, attachments, selected action markers, page count and extraction coverage. Page screening checks both the raw extraction and the cleaned text used for search. This catches some patterns split across lines or interrupted by invisible characters. The limits are 40 MiB input and 500 pages. Each parser has 12 CPU seconds, 20 elapsed seconds, 512 MiB address space and 16 MiB per output file. Screening is heuristic. A clean result cannot establish the safety of opening a PDF.

## 3. Review and sign outside the importer

Only the owner can grant approval. Review the source, permitted use, sensitive content, possible instructions and page quality. A restricted source is reference only. If origin or use rights are uncertain, keep it pending.

| Use | Effect |
|---|---|
| `search` | Eligible for normal retrieval. Pages flagged for instructions or invisible text require an explicit `--study` query. |
| `study` | The entire revision requires `--study`. |
| `reference` | Record a decision without adding passages to search. |

Set `REV` to the 64-character digest, `EXPIRY` to a future UTC date within 365 days in YYYY-MM-DD form, and `REVIEW_NOTE` to a truthful summary of origin evidence, use rights and dispositions. Use no confidential data. Add `--exclude 4 12` to omit those pages. Pages flagged for sensitive patterns are withheld from drafts and must be excluded from retrieval.

```sh
python3 -B -m knowledge review "$REV" --use search --until "$EXPIRY" --evidence "$REVIEW_NOTE"
```

This creates **unsigned** `decision.json` beside the draft. Check the revision, report digest, scope, exclusions and expiry. Provision the owner's Ed25519 **public** key in SubjectPublicKeyInfo PEM form at `~/.config/navigating-ai-security/owner.pem` outside the repository. In a separate trusted signing environment sign the exact bytes of `decision.json`, including the final newline. An owner who already uses OpenSSL can sign there with

```sh
openssl pkeyutl -sign -rawin -inkey "$OWNER_SIGNING_KEY" -in decision.json -out decision.sig
```

Return only the 64-byte signature as `.knowledge/staged/<revision>/decision.sig`. The importer never requests private key material. Re-running review produces a new timestamp and requires a new signature.

```sh
python3 -B -m knowledge approve "$REV"
python3 -B -m knowledge build
python3 -B -m knowledge verify
```

The signature covers the decision and revision digest. The revision covers source and draft hashes, the page map, checks, parser fingerprints and policy. Approval expires at the start of the specified UTC date. Retrieved text remains untrusted data.

## 4. Ask, design and withdraw

### Semantic search

An embedding is a list of numbers that represents the meaning of a passage. Ollama creates one vector for each eligible passage, then embeds your question with the same model. Fieldbook compares those vectors locally and returns up to five distinct PDF pages. For example, try “Who can use a tool?” and compare the results to a keyword search for “authorization”.

Start Ollama. Check `ollama list` for an [embedding model](https://docs.ollama.com/capabilities/embeddings). If you choose the default and need to download it, run `ollama pull embeddinggemma` once. After approving one or more PDFs for search, choose **Create embeddings** in Library or run

```sh
make embed
.venv/bin/python -B -m knowledge search --semantic "Who can use a tool?"
```

- To select another installed model, use `make embed EMBED_MODEL=your-model:tag` or enter its exact name in Library. Choose **Semantic PDFs · Ollama** in Chat or Design. For a generated answer in the CLI, use `python3 -B -m knowledge ask --semantic --model "$LOCAL_MODEL" "Who can use a tool?"` with your local chat model.
- The default excludes study-only passages. For explicit study, check **Include approved study pages** when building and select **Semantic + study · Ollama** when asking. The equivalent commands are `python3 -B -m knowledge embed --study` and `python3 -B -m knowledge search --semantic --study "instruction examples"`. Building again without study removes those vectors. Pending, excluded, sensitive, reference-only and withdrawn pages remain outside retrieval.
- **Update embeddings** or `make embed` reuses matching vectors in `.knowledge/index.sqlite3`. Changing the model or its digest regenerates them. A failed build leaves the previous database intact. Keyword builds remove ineligible rows and leave new passages for the next embedding build. Library displays the coverage. The database, reviews and worker pin stay out of Git.
- The embedding client checks `/api/tags` and `/api/show`, then sends approved passage batches or a question to [Ollama's embed API](https://docs.ollama.com/api/embed). A follow-up may include a previous question. Cosine similarity ranks candidates. Its score does not measure factual accuracy. Verify important answers against the cited pages.
- If a model is unavailable, changed or missing, use **Ask approved PDFs** to search offline. Start Ollama, check the installed tag and update embeddings to resume semantic search. Keep the server local and check [Ollama's local-only settings](https://docs.ollama.com/faq) before sharing any text with it.

### Recover the search index

Use **Library → Rebuild index** to refresh keyword search while preserving valid vectors. If the database is unreadable, the Library still lets you review and withdraw sources. From the repository root, run

```sh
make rebuild
.venv/bin/python -B -m knowledge verify
```

This recreates `.knowledge/index.sqlite3` from current signed reviews and discards cached vectors. It preserves the PDFs, drafts, decisions and withdrawal markers. To restore semantic search use **Create embeddings** or `make embed`. Without Make, use `python3 -B -m knowledge build --fresh` and `python3 -B -m knowledge embed`. Rebuilding cannot renew an expired approval or bypass a failed check. Review or revoke any invalid revision first.

### Keyword search and withdrawal

```sh
python3 -B -m knowledge search "MCP tool manifest"
python3 -B -m knowledge ask "How should a gateway check MCP permissions?"
python3 -B -m knowledge ask --study "indirect prompt injection"
```

The default answers show excerpts with physical PDF pages and draft pointers. Queries recheck source, catalog, approval, expiry and withdrawal. A failed publication leaves the previous cache intact. To withdraw a revision run `python3 -B -m knowledge revoke "$REV"`. Revocation permanently blocks that revision, even with an older cache. Preserve revocation markers when restoring backups.

For optional synthesis, verify that your local server processes requests locally and review its logging policy. Set `LOCAL_MODEL` to a locally provisioned model name. Never include secrets in questions.

```sh
python3 -B -m knowledge ask --model "$LOCAL_MODEL" --design "Limit an inbox assistant to one message"
```

Only explicit chat model selection sends the question and up to five retrieved excerpts to `127.0.0.1:11434/v1/chat/completions`. The browser can include the recent questions described above. The client has no tools, automatic retries, redirects, proxy configuration, remote fallback or persistent chat history. A local server could itself forward requests. An unreachable server or invalid claim format falls back to excerpts or guided help. Citation validation checks the numbers. A reader must still verify that each passage supports the associated claim.
