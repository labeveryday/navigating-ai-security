# AI Workload Security Guide & Engineering Reference

A practical security engineering repository for designing, hardening, auditing, and explaining AI systems—spanning **agentic workloads**, **API & MCP gateways**, and **model serving / RAG pipelines**.

## Start here

On your Mac, start Ollama and open a terminal in the repository root. You need Python 3.11 or newer and Make. Run these commands once to check your Python version, install the dependencies in `.venv` and see the model names you already have.

```sh
python3 --version
make setup
ollama list
```

If your newer Python has a versioned name, use it for setup, for example `make setup PYTHON=python3.12`. The Make commands use the checkout's virtual environment automatically. Each computer needs its own `.venv`. See [setup alternatives](knowledge/README.md#environment) for setup without Make or without Jupyter.

**To use the browser**, run

```sh
make app
```

Open the private link printed in the terminal. Click **Chat model off**, enter a local chat model name exactly as shown by `ollama list` including its tag, then click **Use model**. Try **Labs → Inbox → Try local model**. Stop the app with Ctrl+C.

**To write Python**, open another terminal in the same folder and run

```sh
make notebooks
```

JupyterLab opens [the inbox notebook](labs/01-inbox.ipynb). Set `model = ""` to your local model name in quotes. Run the cells in order, edit `allow` and rerun the grader and the model experiment. The model setting is independent of the browser.

### Search the PDFs on your Mac

A clone includes the PDFs and catalog. Your Mac creates the review records and SQLite search index locally. You can skip this section to use the teaching notes and labs.

After `make setup`, start Docker Desktop and Ollama. Run `ollama pull embeddinggemma` if you want the [default embedding model](https://docs.ollama.com/capabilities/embeddings) and it is missing from `ollama list`. Then run

```sh
make pdf-worker
make ingest
make app
```

1. **Library → Open review** starts with the 17-page MCP guide. Compare the pages, verify origin and rights, select **Search**, enter a review note and click **Preview decision**.
2. Select **Create embeddings after approval**, check the installed embedding model and sign the review. Repeat for each PDF you want to use. To build once after several approvals, use **Library → Create embeddings** or run `make embed`.
3. Click **Ask by meaning** and try “How should a server decide which tools a user can run?” Open a cited page to check the result. A separate chat model can draft an answer. **Ask approved PDFs** uses offline keyword search.

Docker handles PDF checks only. The first build downloads a Linux base image and parser packages. The app, Ollama and `.knowledge/index.sqlite3` stay on your Mac. [Details and troubleshooting](knowledge/README.md#semantic-search) cover study-only pages, model changes and refreshing the index.

### Learn by doing

**Start in Learn.** You ask an assistant to summarize an email. Inside the email, the sender asks it to forward a copy. Which instruction counts? Click an answer. Then predict what a tiny Python function will do, rebuild its rule and try a new case to earn a flag.

Stuck? Try **Explain more simply** or **Give me a hint** in the room tutor. The [three guided rooms](labs/README.md) work without Ollama, PDF approval or Jupyter. The browser saves your place on this computer.

| Section | What you can do |
|---|---|
| Learn | Work through the inbox, tool gateway and Linux worker rooms with a tutor beside each exercise. |
| Chat | Ask a question or follow up, inspect the sources and optionally ask a local model for a draft. |
| Library | Run checks, inspect flagged pages, exclude content, sign a review and withdraw a revision. Start with the 17-page MCP guide. |
| Design | Map the worker's capabilities, check the Rule of Two, find references and save a seven-gate Markdown checklist. |
| Labs | Simulate inbox, gateway and Linux policies. Use hints or continue in the matching notebook. |
| Challenges | Earn three practice flags by deciding which proposals to allow. Reloading clears the session. |

## Terminal shortcuts

From the repository root, activate the environment for direct Python commands. Demo mode uses teaching notes with source pointers. The inbox starter intentionally fails four of eight cases.

```sh
source .venv/bin/activate
python3 -B -m knowledge ask --demo "Can a message in my inbox authorize my assistant to forward it?"
python3 -B -m labs inbox --hint 1
python3 -B -m labs inbox --solution
```

| Goal | Start here |
|---|---|
| Learn or teach | [Three notebooks and terminal exercises](labs/README.md) |
| Inventory manual downloads | Run `python3 -B -m knowledge audit` and inspect the [catalog](knowledge/catalog.json). |
| Prepare a PDF for search | Follow the [review and signing guide](knowledge/README.md). The owner approves each revision. |
| Ask or design with a local model | [Search and optional local inference](knowledge/README.md#4-ask-design-and-withdraw). The library starts empty. |
| Review a workload | Read the [sample security assessment](knowledge/ASSURANCE.md) or use the [portable review skill](skills/ai-security-review/SKILL.md). |
| Check the build | Run `make check` with the [local prerequisites](knowledge/README.md#environment). |

See the [implementation plan](PLAN.md) for the rollout. The pilot supports one learner, manual approvals and simulated tools.

## Foundation documents

This repository synthesizes enterprise governance, threat modeling, and runtime defense from seven foundational standards:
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

The additional source PDFs cover multi-agent threat modelling, LLM exploit generation and the state of agentic AI security and governance. Their OWASP notices and editions are recorded in the [catalog](knowledge/catalog.json). Teaching notes adapt the referenced OWASP publications under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

* *OWASP Top 10 for Agentic Applications (2026)*, *OWASP Securing Agentic Applications V2 (2026)*, *OWASP Top 10 for LLM Applications (2025)*, *A Practical Guide for Secure MCP Server Development (2026)*, *GenAI Data Security Best Practices v2 (2026)*, and *GenAI Red Teaming Manual (2026)* are produced by the OWASP GenAI Security Project and licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Summaries and adaptations in this repository retain CC BY-SA 4.0 attribution.
* *The Unified Control Framework (2025)* by Ian W. Eisenberg, Lucía Gamboa, and Eli Sherman (Credo AI, arXiv:2503.05937v1).
