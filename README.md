# AI Workload Security Guide & Engineering Reference

A practical security engineering repository for designing, hardening, auditing, and explaining AI systems—spanning **agentic workloads**, **API & MCP gateways**, and **model serving / RAG pipelines**.

This repository synthesizes enterprise governance, threat modeling, and runtime defense from seven foundational standards:
1. **Credo AI Unified Control Framework (UCF, 2025)** (`docs/sources/unified-ai-control.pdf`) — Enterprise governance connecting 15 MECE risk types (50 risk scenarios) and regulatory requirements (EU AI Act, Colorado AI Act, ISO/IEC 42001) to 42 auditable controls (`CONTROL-001` to `CONTROL-042`).
2. **OWASP Top 10 for Agentic Applications (2026)** (`docs/sources/OWASP-Top-10-for-Agentic-Applications-2026.pdf`) — The 10 highest-impact agentic failure modes (`ASI01`–`ASI10`), Non-Human Identity mappings (`NHI1`–`NHI10`), CycloneDX/AIBOM supply-chain concepts, and documented real-world exploits.
3. **OWASP Securing Agentic Applications V2 (Oct 2026)** (`docs/sources/Securing-Agentic-Applications-v2.pdf`) — Technical architecture across Six Key Components (`KC1`–`KC6`), cross-cutting design constraints, 18 fail-closed security hooks, MCP supply-chain hardening, VM/runtime containment, and trajectory-based assurance.
4. **OWASP Top 10 for LLM Applications (2025)** (`docs/sources/LLMAll_en-US_FINAL.pdf`) — The foundational model/application-layer taxonomy (`LLM01`–`LLM10`: Prompt Injection, Sensitive Information Disclosure, Supply Chain, Data and Model Poisoning, Improper Output Handling, Excessive Agency, System Prompt Leakage, Vector and Embedding Weaknesses, Misinformation, Unbounded Consumption) that the agentic (`ASI`) and framework (`KC`) taxonomies above build on.
5. **A Practical Guide for Secure MCP Server Development (v1.0, 2026)** (`docs/sources/A-Practical-Guide-for-Secure-MCP-Server-Development.v.1.0.pdf`) — Secure MCP architecture, safe tool design, data validation, prompt-injection controls, auth, and deployment guidance, plus an MCP Security Minimum Bar checklist.
6. **GenAI Data Security Best Practices v2, Part 3** (`docs/sources/genai-data-security-best-practices-v2-part3.pdf`) — Architectural patterns for securing training/fine-tuning pipelines, RAG & memory, and vector stores/embeddings, each with a tiered (Foundational/Hardening/Advanced) implementation path.
7. **GenAI Red Teaming Manual (v1.0, 2026)** (`docs/sources/GenAI-Red-Teaming-Manual-v1.0_Oct26_01.pdf`) — An 8-phase adversarial testing methodology (Planning & Scoping through Post-Engagement & Remediation) mapped to the generative AI systems lifecycle, with a surface-map matrix, test oracles, and real-world case studies.

---

## Core Security Laws Across AI Workloads

### 1. Principle of Least-Agency
Autonomy expands the attack surface. Do not deploy multi-step autonomous reasoning (`KC3`) or broad tool loops where a deterministic workflow (`KC2.1`) or read-only parameter template (`KC6.1.1`) achieves the objective (`ASI02`).

### 2. The Rule of Two (Breaking the Lethal Trifecta)
Exfiltration risk is governed by runtime capability composition rather than any single component. Avoid exposing a single agent runtime to all three legs simultaneously:
1. **Processes untrusted input** (web pages, emails, public issues, third-party RAG docs, MCP tool outputs, uploaded media)
2. **Accesses private or sensitive data/systems** (internal DBs, credentials, source repos, PII)
3. **Communicates externally or mutates external state** (HTTP egress, email/Slack send, file/DB writes)

**Default Architecture:** Remove one leg, or split the workflow across isolated boundaries (such as the CaMeL pattern separating a *Quarantined LLM* with zero tool access for untrusted data parsing from a *Privileged LLM* seeing only structured, provenance-tagged state). Exceptions require layered deterministic egress controls, formal risk ownership, and Human-in-the-Loop (HITL) as a supporting—not sole—safeguard.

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
| **API Hosting & Outbound Gateways** | `KC6.1` (API Access), `KC6.4` (Web Use) | API parameter pollution, SSRF, billing/loop DoS, bot spoofing, `NHI4`/`NHI7` Long-Lived Secrets | Fine-grained OAuth scopes, prepared API parameter templates (`KC6.1.1` over full LLM URL generation `KC6.1.2`), egress domain allowlists & DNS/SSRF segmentation, adaptive token/cost ceilings, RFC 9421 HTTP Message Signatures for bot identity (`CONTROL-006`, `023`, `024`). |
| **Model Serving & Inference Infra** | `KC1` (LLMs, MLLMs, SLMs, Fine-tuned), VM/Cloud Runtime | Model/IP theft, prompt/response leakage, resource exhaustion, drift, unpatched host escape | Document hosted `KC1` provider trust boundaries (retention, isolation, region); for self-hosted serving, enforce encryption/secure enclaves (`CONTROL-002`), minimal VMs, IMDSv2, seccomp/AppArmor/eBPF, ephemeral `tmpfs`, capacity scaling (`CONTROL-008`), and inference lineage logging (`CONTROL-009`, `010`). |

---

## Repository Structure & Usage

* **`docs/sources/` & `docs/extracted/`** — Authoritative PDFs and Markdown extracts (one `.md` per PDF, same stem naming) for rapid search and citation. Every extract is a faithful, non-editorializing conversion of its source — see the provenance note below before adding more.
* **`playbooks/`** — Implementation checklists separated by workload type (Agents, APIs/Gateways, Model Serving/RAG).
* **`templates/`** — Blank worksheets for Design-Time Assurance Scoping, `KC6` Capability Control Matrices, Provenance Schemas, and UCF Auditable Control Configurations.
* **`AGENTS.md`** — System instructions turning any coding agent pointed at this repo into an AI Security Architect & Educator.
* **`skills/ai-security-review/SKILL.md`** — Portable skill definition you can attach to autonomous builder or reviewer agents.

### Expanding This Repo (Recommended Next PDFs)
Drop additional specifications into `docs/sources/` and index them in `docs/extracted/` as your workloads grow. Only add a source after you (or an agent you've explicitly asked to) have fetched and verified it — see the provenance note below.
* **API Hosting Depth:** *OWASP API Security Top 10*
* **Foundation Model & Serving Depth:** *MITRE ATLAS*
* **Supply Chain & Compliance Depth:** *OWASP CycloneDX AIBOM Specification* and *NIST AI RMF 1.0 / Generative AI Profile (NIST AI 600-1)*

> **Provenance note:** every PDF in `docs/sources/` should arrive through a deliberate, verified fetch (known canonical URL, downloaded as raw bytes, sanity-checked before use) — never an agent's own unprompted initiative. This repo's own Rule #5 (Live Supply-Chain & Config Integrity) applies to its own source material, too.

---

## Attribution & Licensing

* *OWASP Top 10 for Agentic Applications (2026)*, *OWASP Securing Agentic Applications V2 (2026)*, *OWASP Top 10 for LLM Applications (2025)*, *A Practical Guide for Secure MCP Server Development (2026)*, *GenAI Data Security Best Practices v2 (2026)*, and *GenAI Red Teaming Manual (2026)* are produced by the OWASP GenAI Security Project and licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Summaries and adaptations in this repository retain CC BY-SA 4.0 attribution.
* *The Unified Control Framework (2025)* by Ian W. Eisenberg, Lucía Gamboa, and Eli Sherman (Credo AI, arXiv:2503.05937v1).
