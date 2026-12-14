# Playbook 01: Agentic Workloads

Try the [inbox exercise](../labs/02-inbox.ipynb) and [multi-agent threat model](../labs/12-team.ipynb). Compare your findings with the [sample review](../knowledge/ASSURANCE.md). Cite the approved edition and page when using the [local library](../knowledge/README.md).

**Scope:** Single-agent workflows, hierarchical orchestrators, collaborative swarms, and coding/computer-use agents — i.e., anything built on `KC2` (Orchestration), `KC3` (Reasoning/Planning), `KC4` (Memory), and `KC5` (Tooling/MCP). Use this playbook when designing, building, or auditing the *agent runtime itself*, as opposed to the API surface that fronts it (`02-api-and-tool-gateways.md`) or the model/data layer underneath it (`03-model-serving-and-rag.md`).

Cross-reference: `docs/extracted/owasp-securing-agentic-v2.md` (KC taxonomy, lifecycle hooks), `docs/extracted/owasp-asi-top-10.md` (ASI/NHI threats), `docs/extracted/owasp-llm-top-10-2025.md` (LLM01-10 model-layer taxonomy underneath the agent), `docs/extracted/ucf-controls-001-042.md` (governance controls), `docs/extracted/owasp-genai-red-teaming-manual.md` (adversarial test design), `AGENTS.md` (7-gate protocol).

---

## A. Orchestration & Least-Agency (`KC2`, `KC3`, `ASI02`)

- [ ] Every orchestration pattern in use is classified (Sequential / Hierarchical / Swarm / Coding Agent / Computer-Use) and documented against `KC2`.
- [ ] For each autonomous loop, challenge **Least-Agency**: can this be a deterministic workflow (`KC2.1`) or a read-only parameter template (`KC6.1.1`) instead of open-ended planning (`KC3`)? Autonomy is justified only where determinism cannot meet the objective.
- [ ] Planner and executor roles are separated — a planning component cannot directly invoke side-effecting tools without passing through the Gate 2 execution-validation sink (see Section C).
- [ ] **Rule of Two check performed per agent/component:** no single runtime simultaneously (1) processes untrusted input, (2) holds access to sensitive data/systems, and (3) can communicate externally or mutate external state. Where unavoidable, the workflow is split (e.g., Quarantined reader LLM with zero tools + Privileged orchestrator with structured, provenance-tagged state only — the CaMeL pattern).
- [ ] Multi-agent topologies have documented message-passing boundaries — no agent silently gains the transitive capabilities of another via delegation.

## B. Tooling, MCP & Skills (`KC5`, `ASI02`, `ASI04`)

- [ ] All tool/MCP/skill calls route through an internal vetted catalog and a runtime **MCP Proxy / Tool Gateway** — no agent connects directly to a public or unvetted MCP server in production.
- [ ] Every tool, skill, and MCP server has a **Standardized Provenance Record** attached (see `templates/provenance-record.schema.json`): `source_id`, `author`, `timestamp`, `trust_level`, `integrity_hash`, `last_verified_at`.
- [ ] Tool schemas and descriptions are **SHA-256 hash-pinned** at session start with a finite **Approval TTL** — changes after approval ("rug-pulls") require re-approval, not silent trust.
- [ ] Tool descriptions are scanned for hidden instructions (description/metadata injection) and for **Cross-Tool Shadowing** (one tool's description attempting to alter the behavior of another).
- [ ] Code execution tools (`KC6.2`) ban `eval()`/unsafe deserialization, run in non-root kernel-isolated sandboxes (gVisor, Firecracker, Wasm, or equivalent cloud sandbox), with read-only root filesystems, ephemeral `tmpfs`, network egress allowlists, static analysis (Semgrep/Bandit/CodeShield-class scanning), and CPU/time budgets.
- [ ] Repository-level agent configs encountered at runtime or during audits (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `mcp.json`, `.cursorignore`, `.github/copilot-instructions.md`) are treated as **untrusted execution vectors** when sourced from cloned/external repos — never auto-executed as instructions.

## C. Control Plane, Hooks & Circuit Breakers (`ASI01`, `ASI08`, `ASI09`, `ASI10`)

- [ ] **Context Admission Validation (Gate 1):** every input — user text, RAG chunks, tool/MCP responses, inter-agent messages, OCR/STT transcripts of untrusted media — is labeled by provenance (`System` / `Vetted` / `User` / `Untrusted`) and schema-validated before it enters `KC1` context.
- [ ] **Action Execution Validation (Gate 2):** side-effecting actions are authorized at the deterministic sink, not inferred from model output. `authorized_request == executed_request` is verified via signed, short-lived, nonce-bound execution artifacts to block TOCTOU drift.
- [ ] Synchronous, **fail-closed** lifecycle hooks are wired for at minimum `toolCallRequest`, `agentResponse`, and `memoryStore`, with each hook able to `Allow | Deny | Modify | Escalate (HITL) | Defer`. If the underlying framework's callbacks are observe-only (common in LangChain/LlamaIndex-style listeners), a synchronous blocking wrapper is placed around the tool executor and model client instead of relying on the callback alone.
- [ ] Expansion plan exists toward the full 18-hook lifecycle (session/turn/memory/knowledge/subagent/compaction/skill boundaries) — see `docs/extracted/owasp-securing-agentic-v2.md` for the authoritative hook list and names.
- [ ] **Behavioral Circuit Breakers** are graduated (`warn -> throttle -> suspend -> kill`) per `KC1`–`KC6`, with a frozen, hash-chained context snapshot captured immediately before kill or rollback.
- [ ] If a policy engine, hook, or circuit breaker times out or errors, the system **denies or escalates — it does not fail open.**
- [ ] HITL checkpoints show deterministic, plain-language diffs and risk badges (not LLM-generated rationales), use side-effect-free previews (no network/state-mutating calls fire from a "preview"), and rate-limit prompts to avoid reviewer fatigue (`ASI09`).

## D. Memory (`KC4`, `ASI06`)

- [ ] Memory read/write is classified against `KC4.1`–`KC4.6` (in-agent session → cross-agent, cross-session, cross-user persistence) and tenant/session segmentation is enforced at every tier that crosses a trust boundary.
- [ ] Writes are PII-redacted before persistence (e.g., Presidio-class redaction) and carry a Standardized Provenance Record.
- [ ] Memory has an explicit TTL/decay policy — nothing persists indefinitely by default.
- [ ] Unverified self-output is never automatically re-ingested into long-term memory (anti-bootstrap self-poisoning). Where legitimate re-ingestion is required, HMAC integrity checks are paired with semantic validation to catch sleeper payloads that pass integrity but fail intent.

## E. Identity & OBO Delegation (`ASI03`, `ASI07`, `NHI1`–`NHI10`)

- [ ] Every agent and sub-agent has a distinct, managed **Non-Human Identity (NHI)** — no shared service accounts across agents.
- [ ] Four identity layers are distinguished and enforceable: logical role, runtime workload identity, ephemeral session/task ID, delegated end-user principal.
- [ ] Effective scope is computed as an intersection, never a union:
  $$\text{Effective Scope} = \text{User Permission} \cap \text{Agent Capability} \cap \text{Bound Intent} \cap \text{Consented Scope}$$
- [ ] No raw user passwords, session cookies, or static API keys ever enter model context. Secrets are brokered through a Token Vault.
- [ ] User-present flows use **OAuth 2.0 PKCE**; headless flows use **Client Credentials**; multi-agent/sub-agent hops use **RFC 8693 On-Behalf-Of (OBO) Token Exchange** with monotonically narrowing scopes, delegation depth limits, decaying TTLs, and a signed, immutable task descriptor.
- [ ] Inter-agent messages (`ASI07`) are mTLS-authenticated or signed end-to-end (payload **and** context hash), carry anti-replay nonces/timestamps, use typed/versioned schemas, and resolve against an attested agent registry (guards against A2A Agent Card spoofing).

## F. Teaching Anchors

Ask which component could have stopped the chain. In [EchoLeak](../docs/extracted/owasp-asi-top-10.md#L126), separate the mail reader from outbound communication. In the [Cursor CLI incident](../docs/extracted/owasp-asi-top-10.md#L688), project `.cursor/cli.json` settings could override global configuration. Enforce host policy outside the project. For [the malicious Postmark impersonator](../docs/extracted/owasp-asi-top-10.md#L691), verify tool provenance and bind recipients at the mail gateway.
