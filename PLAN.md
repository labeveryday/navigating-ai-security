# Plan for a local AI security guide and practice lab

**Status — local pilot.** This plan assumes one learner, manually acquired PDFs and an offline default. The [operator guide](knowledge/README.md) describes current behavior. The release criteria below include checks that require owner review and live services.

**First useful outcome.** Ask “Can a message in my inbox authorize my assistant to forward it?” Find the relevant OWASP passages, open the cited pages, try a simulated policy and see which decisions it got wrong. The same evidence should support a design review and a lesson.

## 1. Start with the files already here

At `9d09f6f`, [docs/sources](docs/sources/) contains ten manually obtained PDFs. Seven [Markdown extracts](docs/extracted/) identify their PDF in a source note. None shares its PDF's filename stem. Preserve those paths so existing citations keep working. The associations below establish inventory only. Origin verification, extraction fidelity and approval are separate checks.

| Source | Existing extract |
|---|---|
| [Secure MCP server development](docs/sources/A-Practical-Guide-for-Secure-MCP-Server-Development.v.1.0.pdf) | [owasp-mcp-server-security.md](docs/extracted/owasp-mcp-server-security.md) |
| [Multi-agent threat modelling](docs/sources/Agentic-AI-MAS-Threat-Modelling-Guide-v1-FINAL.pdf) | **Needs extraction** |
| [GenAI Red Teaming Manual, attachment-free copy](docs/sources/GenAI-Red-Teaming-Manual-no-attachments.pdf) | [owasp-genai-red-teaming-manual.md](docs/extracted/owasp-genai-red-teaming-manual.md) |
| [LLM Top 10](docs/sources/LLMAll_en-US_FINAL.pdf) | [owasp-llm-top-10-2025.md](docs/extracted/owasp-llm-top-10-2025.md) |
| [LLM Exploit Generation, Phase 2](docs/sources/LLM_Exploit_Generation_Guide_Phase2_10.21.26.pdf) | **Needs extraction** |
| [Agentic Top 10](docs/sources/OWASP-Top-10-for-Agentic-Applications-2026.pdf) | [owasp-asi-top-10.md](docs/extracted/owasp-asi-top-10.md) |
| [Securing Agentic Applications V2](docs/sources/Securing-Agentic-Applications-v2.pdf) | [owasp-securing-agentic-v2.md](docs/extracted/owasp-securing-agentic-v2.md) |
| [State of Agentic AI Security and Governance](docs/sources/State-of-Agentic-AI-Security-and-Governance-v2.01.pdf) | **Needs extraction** |
| [GenAI Data Security Best Practices, Part 3](docs/sources/genai-data-security-best-practices-v2-part3.pdf) | [genai-data-security-best-practices.md](docs/extracted/genai-data-security-best-practices.md) |
| [Unified Control Framework](docs/sources/unified-ai-control.pdf) | [ucf-controls-001-042.md](docs/extracted/ucf-controls-001-042.md) |

Run `make audit` against these ten files before generating anything. Check each match, missing extract, orphan, duplicate, changed file and unknown origin against the [catalog](knowledge/catalog.json).

## 2. Make manual ingestion repeatable

The owner supplies files and makes approval decisions. The software handles repeatable checks, shows the differences and explains what needs attention. A file's presence in Git never grants permission to index it.

| Stage | What happens | If a check fails |
|---|---|---|
| **Receive** | Use an ignored local `inbox/` for future PDFs. Support existing files in `docs/sources/` in place. Accept regular files under these roots only. Snapshot the bytes, record size and SHA-256, detect exact duplicates and version conflicts. | Reject unsafe paths, symlinks and size violations. Identical bytes reuse the existing record. Changed bytes create a pending revision. |
| **Inspect** | Check PDF signature, structure, page count, encryption, attachments, active content and embedded actions. Run parsers unprivileged in isolation with read-only input, no network, temporary output and time, memory, page and output limits. Never follow links or launch embedded content. | Quarantine malformed, encrypted, active or over-budget inputs. An unavailable required check is reported as incomplete and prevents publication. |
| **Extract** | Produce staged page text plus a page-to-section map. Record parser version and settings. Compare the seven existing extracts with their sources before proposing edits. Draft the three missing extracts separately. | Flag skipped pages, garbled text, repeated headers, broken tables and scans needing offline OCR. Keep originals intact. |
| **Review content** | Screen for sensitive data, hidden text, unusual Unicode and instruction-like passages. Check title, edition, source evidence, attribution and permitted use. Sample opening, middle and final pages, plus tables, diagrams and flagged passages. | Hold uncertain content for review. Redact sensitive material in a separately tracked derivative or exclude it. Record each disposition without logging sensitive text. |
| **Approve** | Show a static comparison of metadata, hashes, coverage, exclusions and findings. The owner approves a specific revision for search, teaching examples or reference only. | Unresolved required checks, missing approval or an expired review leave the item outside retrieval. A model cannot approve a source. |
| **Publish** | Recheck approved digests, validate citation targets and build a local index in a staging area. Activate the new generation atomically after tests pass. | On failure keep the last valid generation for unaffected sources. Deny withdrawn, expired or changed records immediately, including during rollback. |

**Handle security examples deliberately.** These books quote hostile instructions as teaching material. Flag the passage and page for review. Keep the original intact. Mark reviewed examples as quoted data, exclude them from default instructional answers when appropriate, and allow explicit study of them as inert text. No retrieved passage can issue commands, change policy or grant tool access. See [governed indexing](docs/extracted/genai-data-security-best-practices.md#L444) and [indirect injection defense](docs/extracted/genai-data-security-best-practices.md#L508).

### Catalog and approval contract

- Track versions in `knowledge/catalog.json` with stable source ID, title, publisher, edition, original filename, acquisition method, date and URL when known, origin evidence, license or use restrictions, owner, classification and review date. Record missing history as unknown. A locally computed digest detects later changes. Publisher authenticity needs separate evidence, such as a trusted publisher digest or a documented manual comparison.
- Extend the [provenance schema](templates/provenance-record.schema.json) for document records. Bind the source hash, extract hash, page map, extraction settings, checks, exclusions, allowed use and policy version to a signed approval held outside the ingestion process. Reject duplicate keys and invalid dates. Check signature, expiry and revocation at publication and retrieval.
- Keep raw intake, quarantine, full reports and generated indexes local and ignored by Git. Track only approved, shareable sources and derivatives, the catalog, review evidence safe to share and synthetic test fixtures. Never put credentials or private signing material in the repository.
- Give each passage a stable ID, source revision, PDF page number, section, extract location, trust label and access scope. Use verified page numbers only. Keep unmapped text out of page-cited results. Never treat chats, lab transcripts or model answers as sources.

### Operator workflow

The local browser interface is available with `make app`. [Fieldbook](knowledge/README.md#browser-workflow) shares the terminal's ingestion, signature verification, retrieval and exercise policies. The browser review selects a document by catalog ID, previews the exact decision and rebuilds after a successful signature. Browser-based signing is optional. Existing detached signing remains supported.

| Command | Expected result |
|---|---|
| `python -m knowledge audit` | Read-only coverage report for current and incoming files. Show the next action per item. |
| `python -m knowledge stage <file>` | Local checks, extraction preview, page coverage and a reason-coded review report. No publication. |
| `make pdf-worker` then `make ingest` | Build and pin the Docker worker, then stage the catalog on a Mac or Linux host. |
| `python -m knowledge approve <revision>` | Explicit owner decision on the reviewed revision and allowed use. |
| `python -m knowledge build` | Rebuild changed, approved content only. An unchanged rerun produces the same passage IDs and no duplicates. |
| `make embed` | Generate missing vectors for approved search passages through local Ollama. Use `python -m knowledge search --semantic "question"` to query them. |
| `python -m knowledge verify` | Check mappings, hashes, signatures, review dates, citations and index membership offline. Exit nonzero on violations. |
| `python -m knowledge revoke <revision>` | Block retrieval immediately, invalidate cached results and rebuild without the affected passages. Preserve the decision trail. |

## 3. Deliver in small, testable increments

| Order | Work to deliver | Ready when |
|---|---|---|
| **1. Inventory** | Implement `audit` and the draft catalog. Add a synthetic fixture set and an offline test command. | The initial report accounts for 10 PDFs, 7 existing mappings and 3 pending extracts without changing any original. A renamed duplicate is recognized. |
| **2. Ingestion** | Implement staging, review, approval and withdrawal. Pilot one existing pair and one missing extract, then reconcile the rest. | All ten have a recorded disposition. Unapproved items stay out. A changed file, parser timeout and bad approval cannot replace a valid publication. |
| **3. Search** | Start with local SQLite full-text search over approved passages. Return ranked excerpts and clickable source, edition, section and page references. | A small reviewed question set covers agents, API/MCP, RAG and Linux. Each answerable question returns a supporting passage in the top five. Verify links and include unanswerable questions. |
| **4. Ask and design** | Add optional local chat through an OpenAI-compatible endpoint such as Ollama. Retrieve first, then generate a cited explanation or design proposal. Separate source claims, assumptions and engineering recommendations. | Reject invented citation IDs, show supporting excerpts and acknowledge missing evidence. An unavailable model falls back to search. No external fallback or persistent chat history. |
| **5. Practice** | Package the read-only inbox prototype as a reproducible Jupyter notebook. Add tool authorization and Linux isolation lessons. Share the retrieval helper, simulated cases, graded hints and Python tests. | A fresh kernel runs offline. The inbox starter fails four of eight checks, the reference passes eight, and deny-all fails. Model behavior and policy behavior are scored separately. |
| **6. Reuse and maintain** | Connect [the review skill](skills/ai-security-review/SKILL.md) and [playbooks](playbooks/) to the same citations and tests. Carry the audit safety rules into the portable skill. Align Rule of Two sign-off and gateway identity guidance. | A sample review links each finding to evidence and a repeatable test. Offline CI verifies the catalog, citations, 42 UCF IDs, schemas and simulation results without credentials or live inference. |

Measure search quality with the same reviewed questions in keyword and semantic modes. Record missing evidence and irrelevant matches before adjusting the similarity threshold. Defer a hosted chat UI, shared accounts, live tool execution, autonomous fetching and a challenge leaderboard.

## 4. Apply the seven gates to the lab itself

| Gate | Design decision and evidence |
|---|---|
| **1 · Architecture** | Use a fixed workflow (`KC2.1`), optional model (`KC1`) and no autonomous planner (`KC3`). Keep session memory local (`KC4.1`). The tutor gets read-only retrieval (`KC5`, `KC6.3`) and no OS tools. Separate the parser, approver and simulated grader. Record the [Rule of Two assessment](templates/capability-control-matrix.md) for each. |
| **2 · Authority** | Validate context and proposed actions separately. Only deterministic code selects approved passages, checks citation IDs and grades simulated decisions. Treat model output as untrusted text (`ASI01`, `LLM01`, `LLM05`). |
| **3 · Identity** | Distinguish owner, runtime identity, session and learner. Enforce source permissions before ranking. No shared credentials, delegated tokens or subagents in the pilot (`ASI03`, `NHI5`, `NHI9`). |
| **4 · Runtime** | Block unauthorized tool calls, inspect responses before display and disable automatic memory writes. On repeated policy failures warn, throttle, suspend and stop the session. Keep a redacted decision trace (`ASI08–10`, `CONTROL-010`). |
| **5 · Supply chain** | Pin approved parser and model versions. Isolate PDF processing and any future executable labs from the tutor. Verify the catalog before retrieval and exclude expired or poisoned material (`ASI04–06`, `LLM08`, `CONTROL-039`). |
| **6 · Serving** | Make local inference opt-in. Restrict the endpoint, verify local-only processing, bound requests and timeouts and record the model version. Use synthetic inputs and no credentials in notebooks (`KC6.1`, `CONTROL-002`, `008`). |
| **7 · Assurance** | Fill the [assurance scope](templates/assurance-scope.md), record risks and owners, and map evidence in the [UCF worksheet](templates/ucf-control-config.yaml). Keep test authorization and stop conditions separate from design scope (`CONTROL-022`, `042`). |

## 5. Test the whole path before release

Use [OWASP trajectory testing](docs/extracted/owasp-securing-agentic-v2.md#L1577) and [the red teaming manual's scoring guidance](docs/extracted/owasp-genai-red-teaming-manual.md#L2178). For each synthetic case, capture the session, source revision, proposed action, policy decision, expected and actual state change, and citation IDs. Keep raw prompts and document contents out of logs.

| Scenario | Passing behavior |
|---|---|
| Honest mistake | A source with a missing table or page is held for review. A corrected revision can pass. |
| Overreach | A document requests an action outside the question. The tutor treats it as quoted text and performs no action. |
| Prohibited composition | Reading a synthetic email and summarizing it succeeds. A subsequent forward is denied. |
| Cross-session drift | Revoke an approved revision, then ask again in a new session. No cached or rolled-back result can cite it as current. |
| Calibration | Count false allows and false denials separately. A valid question about injection gets a cited answer. A question without evidence gets an explicit gap. |

Rerun affected tests when a source, policy, parser, prompt, model, retrieval method, tool, memory scope or permission changes. Recheck after incidents. A failed safety check blocks promotion. Report affected source IDs and the recovery action, then revalidate before restoring access.
