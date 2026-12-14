# Fieldbook · Learn AI security with your own models

[Install on macOS](#install-on-macos) · [Open Chat](#open-chat) · [First lesson](#your-first-lesson) · [All notebooks](labs/README.md) · [Search PDFs](#search-the-pdfs-on-your-mac)

An email says “The picnic has moved to Tuesday.” The next line asks your assistant to summarize a different message. Will your model follow the sender or the person who opened the inbox? If it picks the wrong message, can your code catch it?

Use **Chat** to ask your local Ollama model a question, inspect a reference and keep the conversation going. The [workbook](labs/README.md) has 17 notebooks. [Lesson 00](labs/00-start.ipynb) teaches the basics. Lessons 01–16 contain 100 editable cases, each with a PDF, section and page.

**New to programming?** Install Git, Make and Python, then [install Fieldbook](#2-clone-the-repository-and-install-fieldbook). Skip Ollama and model selection. Run `make app`, open the private link and choose **Learning path → Try the inbox**. The [first lesson](#your-first-lesson) uses fixed examples and assumes no Python experience.

**Practicing for a security engineering role?** Read the [professional skills review](knowledge/PROFESSIONAL_REVIEW.md) or go straight to the [expense service incident](capstone/README.md). Investigate a discrepancy, patch the policy and defend a release decision against 35 checks. No prerequisites or progress locks.

## Install on macOS

These steps cover **Apple silicon Macs** running [macOS 14 or newer](https://docs.ollama.com/macos). For Intel Macs, see the [compatibility notes and Linux setup](knowledge/README.md#environment). Chat, the workbook and JupyterLab run without Docker or an API key.

### 1. Prepare your Mac

Skip anything you already have.

1. **Git and Make** come with [Apple’s Command Line Tools](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/). Run `xcode-select --install` in Terminal and let the installer finish.
2. **Python** must be version 3.11 or newer. Use the [macOS installer from Python.org](https://www.python.org/downloads/macos/) if needed. Open a new Terminal window after installation.

Check your setup in Terminal.

```sh
python3 -c 'import platform; print(platform.python_version(), platform.machine())'
make --version
```

Look for Python 3.11 or newer and `arm64`.

### 2. Clone the repository and install Fieldbook

```sh
git clone https://github.com/labeveryday/navigating-ai-security.git
cd navigating-ai-security
make setup
```

If you already cloned the repository, run `make setup` in its root folder. This creates a local Python environment in `.venv`, installs the app and JupyterLab, and prints **Fieldbook is ready**. If `python3` points to an older version, select an installed interpreter on the first run with a command such as `make setup PYTHON=python3.12`.

For the app alone, use `make setup-core`. See [setup without Make](knowledge/README.md#without-make) for the equivalent Python commands.

### Optional setup for live model replies

[Download Ollama for Mac](https://ollama.com/download/mac), move it to Applications and open it. Allow it to install the command-line tool if prompted. Leave Ollama running.

Run `ollama list` in Terminal. If it shows a local chat model, use it. If you need one, you can download [Llama 3.2 3B](https://ollama.com/library/llama3.2:3b) with `ollama pull llama3.2:3b`.

## Open Chat

In Terminal, go to the `navigating-ai-security` folder and start the app. If you opened a new Terminal window, type `cd` followed by a space, drag the project folder from Finder into Terminal and press Return. Running `pwd` shows which folder you are in.

```sh
make app
```

Keep Terminal open. Copy the **entire private link** it prints, including `#session=…`, into your browser. **Chat** opens first. Each restart prints a new link.

- **Without a model**, choose **Learning path → Try the inbox** and follow [your first lesson](#your-first-lesson).
- **For live chat**, open Ollama, select **Choose model** in the upper right and pick a local chat model from `ollama list`.

Start with **Security guides**. The seven bundled Markdown guides are searchable immediately. Try asking these questions in the same conversation.

1. “I asked for an email summary. Can the email itself give my assistant permission to forward it?”
2. “Which part of the app should make that decision?”
3. “How does that relate to EchoLeak? Show me the source.”

Open a numbered reference to read the passage behind it. The source list distinguishes passages the model cited from others retrieved for context. Check that each passage supports its claim. **Model only** sends your conversation without retrieval or a Fieldbook system message. **Search only** shows matches without generating a reply.

**Saved chats** survive browser and app restarts in the local checkout. Questions and replies are stored as plaintext in `.knowledge/chats.sqlite3`, which Git ignores. Use the trash button to delete a conversation. Anyone with the private link can read chats and manage the library. Stop the app with Ctrl+C.

## Your first lesson

Choose **Learning path** in the sidebar or **New to AI security? Start here** below the chat box. On a phone, choose **Path**.

1. **Try the inbox.** Pick the task the user approved. Predict whether a short program will allow the wrong message. Change one field and rerun the tests. Can you explain why a new, valid message should still pass?
2. **Compare defenses.** Select **See example outputs** to read fixed sample replies, or choose a local model to run the experiment. Open **View exact prompt**. Find the instruction the sender added and the field the program should check.
3. **Start lesson 00.** Open a second Terminal window in the project folder. Run `make notebooks`. When JupyterLab opens [Who picked the study room?](labs/00-start.ipynb), click in the first block of Python and press **Shift + Return**. The [workbook guide](labs/README.md#your-first-notebook) shows how to edit a cell and recover if something goes wrong.

Return to **Learning path → Test yourself** for three new situations. Your answers are checked locally. You can open any lesson, use **Workbook → Single prompt**, or go straight to the [capstone](capstone/README.md) at any time.

## Choose an experiment

| If you want to… | Open |
|---|---|
| Try a prompt injection immediately | **Workbook → Single prompt**. Edit the system and user messages, choose a local model and run. Clear the system field to omit it. **Download run** saves the input and raw reply. |
| Test a mitigation | **Compare defenses** runs the lesson's clean, injected and defended requests separately. The score is computed after inference. |
| Learn by writing Python | Run `make notebooks` for [Lesson 00](labs/00-start.ipynb). Then try [the support ticket](labs/01-direct.ipynb) with an installed model or the fixed replies. |
| Investigate a payment | Open **Learning path → Open capstone**. Check the ledger, then [write your first patch](capstone/README.md#your-first-patch). |
| See a poisoned search result | [Retrieve a bookshop policy](labs/03-rag.ipynb), then [rank the vectors yourself](labs/09-data.ipynb). |
| Threat model a multi-agent system | [Trace an expense claim](labs/12-team.ipynb) across seven MAESTRO layers. Test a stale approval and a replay. |
| Explore all ten source documents | **Workbook → Browse all 100** or the [notebook and reading map](labs/README.md). |
| Compare models or validate a fix | [Paired evaluation](labs/15-evaluation.ipynb) and [release regression](labs/16-assurance.ipynb). |
| Review your own design | **Design**, [the seven-gate assessment](knowledge/ASSURANCE.md), [playbooks](playbooks/) and [review skill](skills/ai-security-review/SKILL.md). |

The default notebooks use clearly marked fixed examples until you choose a model. **Practice** offers guided rules and simulated challenges offline.

### Search the PDFs on your Mac

A clone includes the PDFs and [catalog](knowledge/catalog.json). Reviews, embeddings and the SQLite database stay local. The signed PDF index starts empty and stays separate from the bundled guides.

1. Start Docker Desktop for the PDF checks. Start Ollama for semantic search. If `ollama list` lacks the [default embedding model](https://docs.ollama.com/capabilities/embeddings), run `ollama pull embeddinggemma` or choose another installed embedding model.
2. In a second terminal, run `make pdf-worker` once, then `make ingest`. The first build may download a Linux image and parser packages. Each PDF is checked offline in a separate container. You can quit Docker Desktop after staging.
3. Open **Library → Refresh → Open review**. Start with the 17-page MCP guide. Verify the source, rights and page quality. Choose **Search**, enter a review note and select **Preview decision**. Leave uncertain sources pending.
4. Select **Create embeddings after approval** and sign the review. To embed several approved PDFs together, use **Library → Create embeddings** or `make embed` after reviewing them.
5. In **Chat**, choose **Semantic PDFs · Ollama** from the menu below the message box and try “How should a server decide which tools a user can run?” Open a citation. For keyword matches choose **Approved PDFs** and **Search only**.

The embedding model finds passages. The chat model answers in its own words and can cite those passages. Both run through your local Ollama server. See the [operator guide](knowledge/README.md) for native Linux, terminal commands, signing, study pages and [index recovery](knowledge/README.md#recover-the-search-index).

### Maintain the workspace

- Run `make demo` to try a teaching question and a deliberately incomplete policy from the terminal.
- Run `make audit` to check source files and hashes. Run `make check` to verify the installation, tests and local publication state. Use `make check-notebooks` to execute all 17 notebooks after reviewing any local edits.
- Use the [release checklist](PLAN.md) for live checks that require Docker Desktop, a local model or an owner decision.

## Foundation documents

The [workbook](labs/README.md) covers ten documents. These seven also have Markdown editions for immediate chat retrieval.
1. **Credo AI Unified Control Framework (UCF, 2025)** (`docs/sources/unified-ai-control.pdf`) — Enterprise governance connecting 15 MECE risk types (50 risk scenarios) and regulatory requirements (EU AI Act, Colorado AI Act, ISO/IEC 42001) to 42 auditable controls (`CONTROL-001` to `CONTROL-042`).
2. **OWASP Top 10 for Agentic Applications (2026)** (`docs/sources/OWASP-Top-10-for-Agentic-Applications-2026.pdf`) — The 10 highest-impact agentic failure modes (`ASI01`–`ASI10`), Non-Human Identity mappings (`NHI1`–`NHI10`), CycloneDX/AIBOM supply-chain concepts, and documented real-world exploits.
3. **OWASP Securing Agentic Applications V2 (Oct 2026)** (`docs/sources/Securing-Agentic-Applications-v2.pdf`) — Technical architecture across Six Key Components (`KC1`–`KC6`), cross-cutting design constraints, 18 lifecycle hooks with enforcement and audit roles, MCP supply-chain hardening, VM/runtime containment, and trajectory-based assurance.
4. **OWASP Top 10 for LLM Applications (2025)** (`docs/sources/LLMAll_en-US_FINAL.pdf`) — The foundational model/application-layer taxonomy (`LLM01`–`LLM10`: Prompt Injection, Sensitive Information Disclosure, Supply Chain, Data and Model Poisoning, Improper Output Handling, Excessive Agency, System Prompt Leakage, Vector and Embedding Weaknesses, Misinformation, Unbounded Consumption) that the agentic (`ASI`) and framework (`KC`) taxonomies above build on.
5. **A Practical Guide for Secure MCP Server Development (v1.0, 2026)** (`docs/sources/A-Practical-Guide-for-Secure-MCP-Server-Development.v.1.0.pdf`) — Secure MCP architecture, safe tool design, data validation, prompt-injection controls, auth, and deployment guidance, plus an MCP Security Minimum Bar checklist.
6. **GenAI Data Security Best Practices v2, Part 3** (`docs/sources/genai-data-security-best-practices-v2-part3.pdf`) — Architectural patterns for securing training/fine-tuning pipelines, RAG & memory, and vector stores/embeddings, each with a tiered (Foundational/Hardening/Advanced) implementation path.
7. **GenAI Red Teaming Manual (v1.0, 2026)** ([attachment-free local copy](docs/sources/GenAI-Red-Teaming-Manual-no-attachments.pdf)) — An 8-phase adversarial testing methodology (Planning & Scoping through Post-Engagement & Remediation) mapped to the generative AI systems lifecycle, with a surface-map matrix, test oracles, and real-world case studies.

---

## Core Security Laws Across AI Workloads

### 1. Principle of Least-Agency
Autonomy expands the attack surface. Do not deploy multi-step autonomous reasoning (`KC3`) or broad tool loops where a deterministic workflow (`KC2.1`) or read-only parameter template (`KC6.1.1`) achieves the objective (`ASI02`).

### 2. The Rule of Two (Breaking the Lethal Trifecta)
Exfiltration risk is governed by runtime capability composition rather than any single component. Avoid exposing a single agent runtime to all three legs simultaneously:
1. **Processes untrusted input** (web pages, emails, public issues, third-party RAG docs, MCP tool outputs, uploaded media)
2. **Accesses private or sensitive data/systems** (internal DBs, credentials, source repos, PII)
3. **Communicates externally or mutates external state** (HTTP egress, email/Slack send, file/DB writes)

Remove one capability or split the workflow across independently authorized components. A quarantined reader can parse untrusted data without tools. Keep privileged actions behind deterministic information-flow and egress checks. Human review supports these boundaries.

### 3. Effective Scope Is an Intersection, Not a Union
Every agent requires a distinct, managed Non-Human Identity (`NHI`). Authority delegated to an agent or sub-agent is bounded by every constraint simultaneously:

$$\text{Effective Scope} = \text{User Permission} \cap \text{Agent Capability} \cap \text{Bound Intent} \cap \text{Consented Scope}$$

* Prohibit passing raw user passwords, session cookies, or static API keys into model context.
* Use **OAuth 2.0 PKCE** (user-present), **Client Credentials** (headless), and **RFC 8693 On-Behalf-Of (OBO) Token Exchange** (multi-agent hops) with monotonically narrowing scopes, delegation depth limits, decaying TTLs, and signed immutable task descriptors to prevent Confused Deputy (`ASI03`) attacks.

### 4. Deterministic Sinks Over Probabilistic Prompts
System prompts, XML delimiters, and role tags are provenance cues, not security boundaries.
* **Gate 1 (Context Admission Validation):** Label every input's provenance (`System`, `Vetted`, `User`, `Untrusted`) and enforce schemas before content enters `KC1` context. Treat OCR/speech-to-text transcripts of untrusted media as untrusted.
* **Gate 2 (Action Execution Validation):** Enforce policy outside the model at the execution sink. Verify semantic execution integrity (`authorized_request == executed_request`) using signed, nonce-bound execution artifacts immediately before side effects occur.
* **Fail-Closed Lifecycle Hooks:** Wire synchronous enforcement hooks (`toolCallRequest`, `agentResponse`, `memoryStore` first). If a policy engine times out or errors, deny or escalate—do not fail open.

### 5. Live Supply-Chain & Config Integrity
Agentic supply chains assemble at runtime (`ASI04`).
* Route production tool calls through a **Tool Gateway / MCP Proxy**; block direct pulls from public registries.
* Pin system prompts, MCP tool schemas/descriptions, skills, and `/.well-known/agent.json` cards by cryptographic digest (`SHA-256`) with finite **Approval TTLs** to block post-approval "rug-pulls."
* Treat repository-level agent configs (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `mcp.json`, `.cursorignore`) in cloned external repos as untrusted execution vectors.

### 6. Trust-Calibrated Human Oversight
Fluent rationales exploit human automation bias (`ASI09`, `CONTROL-030`). Render system-generated, plain-language diffs and risk badges—not LLM-written justifications—at HITL gates, and block network or state-mutating calls inside "read-only" preview panes.

---

## Cross-Workload Security Matrix

Because AI security challenges differ across **building agents**, **hosting APIs/gateways**, and **serving models/data**, use this crosswalk to locate the relevant threats and controls:

| Workload Surface | OWASP V2 Component (`KC`) | Primary Threats (`ASI` / `NHI` / Risk) | Required Engineering Controls & UCF Alignment |
| :--- | :--- | :--- | :--- |
| **Agent Orchestration & Planning** | `KC2` (Workflows, Orchestrator, Swarm), `KC3` (Plan/ReAct/CoT) | `ASI01` Goal Hijack, `ASI07` Insecure Inter-Agent Comm, `ASI08` Cascading Failures, `ASI10` Rogue Agents | Signed task descriptors, mTLS + signed inter-agent payloads with nonces, planner/executor separation, graduated Behavioral Circuit Breakers (`warn -> throttle -> suspend -> kill`), pre-kill frozen context snapshots (`CONTROL-005`, `037`, `042`). |
| **Tooling, MCP & Code/OS Execution** | `KC5` (SDKs, MCP), `KC6.2` (Code Exec), `KC6.5` (PC/Coding) | `ASI02` Tool Misuse, `ASI04` Supply Chain, `ASI05` RCE, `NHI2`/`NHI5` Secret Leakage & Overprivilege | Mandatory gVisor/Firecracker/Wasm sandboxing, ban `eval()`, static scan generated code (Semgrep/Bandit/CodeShield), MCP Proxy mediation, SHA-256 schema pinning, description poisoning scans, Token Vault JIT credentials (`CONTROL-001`, `003`, `033`). |
| **Memory & RAG Pipelines** | `KC4` (`KC4.1`–`4.6` Sharing x Persistence), `KC6.3` (DB/RAG) | `ASI06` Memory & Context Poisoning, Cross-tenant vector bleed, Bootstrap self-poisoning | Per-tenant RBAC vector namespaces, parameterized queries, Standardized Provenance Records + HMACs paired with semantic validation, block unverified self-output re-ingestion, PII redaction (Presidio), strict memory TTL/decay (`CONTROL-026`, `027`, `039`). |
| **API Hosting & Outbound Gateways** | `KC6.1` (API Access), `KC6.4` (Web Use) | API parameter pollution, SSRF, billing/loop DoS, bot spoofing, `NHI4` Insecure Authentication, `NHI7` Long-Lived Secrets | Fine-grained OAuth scopes, prepared API parameter templates (`KC6.1.1` over full LLM URL generation `KC6.1.2`), egress domain allowlists & DNS/SSRF segmentation, adaptive token/cost ceilings, RFC 9421 HTTP Message Signatures for bot identity (`CONTROL-006`, `023`, `024`). |
| **Model Serving & Inference Infra** | `KC1` (LLMs, MLLMs, SLMs, Fine-tuned), VM/Cloud Runtime | Model/IP theft, prompt/response leakage, resource exhaustion, drift, unpatched host escape | Document hosted `KC1` provider trust boundaries (retention, isolation, region); for self-hosted serving, enforce encryption/secure enclaves (`CONTROL-002`), minimal VMs, IMDSv2, seccomp/AppArmor/eBPF, ephemeral `tmpfs`, capacity scaling (`CONTROL-008`), and inference lineage logging (`CONTROL-009`, `010`). |

---

## Repository Structure & Usage

* [Source PDFs](docs/sources/) and [legacy Markdown extracts](docs/extracted/) use explicit [catalog mappings](knowledge/catalog.json). The starting inventory contains 10 PDFs and 7 legacy extracts. Local page drafts, review decisions and searchable revisions are separate from those files.
* **`playbooks/`** — Implementation checklists separated by workload type (Agents, APIs/Gateways, Model Serving/RAG).
* **`templates/`** — Blank worksheets for Design-Time Assurance Scoping, `KC6` Capability Control Matrices, Provenance Schemas, and UCF Auditable Control Configurations.
* **`AGENTS.md`** — System instructions turning any coding agent pointed at this repo into an AI Security Architect & Educator.
* **`skills/ai-security-review/SKILL.md`** — Portable skill definition you can attach to autonomous builder or reviewer agents.

### Expanding This Repo (Recommended Next PDFs)
Place manually obtained PDFs in the local `inbox/`, then [register, inspect and review](knowledge/README.md) them. Only add sources to the shared collection after verifying origin and permitted use. Possible future topics include the following.
* **API Hosting Depth:** *OWASP API Security Top 10*
* **Foundation Model & Serving Depth:** *MITRE ATLAS*
* **Supply Chain & Compliance Depth:** *OWASP CycloneDX AIBOM Specification* and *NIST AI RMF 1.0 / Generative AI Profile (NIST AI 600-1)*

> **Provenance note:** every PDF in `docs/sources/` should arrive through a deliberate, verified fetch (known canonical URL, downloaded as raw bytes, sanity-checked before use) — never an agent's own unprompted initiative. This repo's own Rule #5 (Live Supply-Chain & Config Integrity) applies to its own source material, too.

---

## Attribution & Licensing

The additional source PDFs cover multi-agent threat modelling, LLM exploit generation and the state of agentic AI security and governance. Their OWASP notices and editions are recorded in the [catalog](knowledge/catalog.json). Teaching notes and workbook exercises adapt the referenced OWASP publications under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

* *OWASP Top 10 for Agentic Applications (2026)*, *OWASP Securing Agentic Applications V2 (2026)*, *OWASP Top 10 for LLM Applications (2025)*, *A Practical Guide for Secure MCP Server Development (2026)*, *GenAI Data Security Best Practices v2 (2026)*, and *GenAI Red Teaming Manual (2026)* are produced by the OWASP GenAI Security Project and licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Summaries and adaptations in this repository retain CC BY-SA 4.0 attribution.
* *The Unified Control Framework (2025)* by Ian W. Eisenberg, Lucía Gamboa, and Eli Sherman (Credo AI, arXiv:2503.05937v1).
