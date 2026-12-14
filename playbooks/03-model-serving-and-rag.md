# Playbook 03: Model Serving & RAG

Try the [retrieval exercise](../labs/03-rag.ipynb) and [worker isolation lab](../labs/06-linux.ipynb). Compare your findings with the [sample review](../knowledge/ASSURANCE.md). Cite the approved edition and page when using the [local library](../knowledge/README.md).

**Scope:** The model/inference layer (`KC1`) and the retrieval/data layer that feeds it (`KC6.3` DB/RAG, and the persistence side of `KC4` Memory) — both hosted third-party model APIs and self-hosted inference infrastructure, plus vector stores and retrieval pipelines. Use this playbook when designing, building, or auditing *what the model is served from and what it retrieves*, as opposed to the agent loop built on top of it (`01-agentic-workloads.md`) or the network boundary around it (`02-api-and-tool-gateways.md`).

Cross-reference: `docs/extracted/owasp-securing-agentic-v2.md` (`KC1` component, VM/runtime containment, trajectory assurance), `docs/extracted/ucf-controls-001-042.md` (`CONTROL-002`, `008`, `009`, `010` and related), `docs/extracted/owasp-asi-top-10.md` (`ASI06` memory/context poisoning), `docs/extracted/owasp-llm-top-10-2025.md` (`LLM08` Vector and Embedding Weaknesses, `LLM04` Data and Model Poisoning), `docs/extracted/genai-data-security-best-practices.md` (tiered architectural patterns for training pipelines, RAG/memory, and vector stores).

---

## A. `KC1` Trust Boundaries

- [ ] For every model in use, document whether it is **hosted (third-party API)** or **self-hosted (owned weights/runtime)** — the control set differs materially between the two.
- [ ] For hosted providers: data retention policy, secondary-training/opt-out policy, tenant isolation guarantees, hosting region(s), and version/drift behavior (silent model updates) are documented and reviewed, not assumed.
- [ ] For self-hosted models: weight provenance and integrity are verified (hashes/signatures against a known-good source) before deployment — unverified weights are an untrusted artifact like any other dependency.
- [ ] Prompt/response logging and retention at the model boundary is scoped deliberately — sensitive context sent to a hosted `KC1` provider is treated as having left your trust boundary the moment it's transmitted.
- [ ] Multimodal inputs that pass through `KC1` (images, audio) and any OCR/STT transcription of them are labeled `Untrusted` at the point of transcription, same as any other untrusted input (`ASI01`), not re-trusted just because the transcription step itself is first-party.
- [ ] If this workload trains or fine-tunes a model, the training/fine-tuning pipeline has been reviewed against the six architectural patterns in `docs/extracted/genai-data-security-best-practices.md` Chapter 5 (training & fine-tuning pipeline security), at minimum reaching the Tier 1 (Foundational) bar for each applicable pattern.

## B. Self-Hosted Infrastructure Hardening (`CONTROL-002`, `008`, `009`)

- [ ] Model assets (weights, adapters, fine-tune artifacts) are encrypted at rest and, where available, served from **secure enclaves** or equivalent confidential-compute isolation.
- [ ] Serving VMs/containers use minimal base images, **IMDSv2** (or equivalent instance-metadata hardening) to block SSRF-to-metadata attacks, and **seccomp/AppArmor/eBPF**-based syscall restriction.
- [ ] Ephemeral storage (`tmpfs`) is used for any transient inference scratch space; nothing persists on the host beyond the request lifecycle unless explicitly required and reviewed.
- [ ] Host escape surface is minimized — no unnecessary privileged containers, no shared kernel between untrusted-workload tenants without additional isolation (gVisor/Firecracker-class boundary where multi-tenant).
- [ ] Capacity/load planning accounts for adversarial amplification (a single caller driving disproportionate inference cost) — not sized only for expected benign traffic.

## C. Vector Stores & RAG Access Control (`KC6.3`, `ASI06`)

- [ ] Vector retrieval enforces **per-tenant RBAC namespaces** — a query under tenant/session A cannot retrieve vectors written under tenant/session B, enforced at the data layer, not only in application logic.
- [ ] All vector-store queries are parameterized — no string-concatenated or LLM-assembled raw query construction against the vector DB or its metadata filters.
- [ ] Documents/chunks ingested into the RAG index carry a **Standardized Provenance Record** (`templates/provenance-record.schema.json`): source, author, timestamp, trust level, integrity hash, last-verified timestamp.
- [ ] PII is redacted (e.g., Presidio-class redaction) **before** write into the vector store, not only at retrieval/read time.
- [ ] Retrieved RAG content is labeled `Untrusted` (or `Vetted`, per its provenance record) when it enters model context — third-party RAG documents are a documented injection vector (`ASI01`, `LLM08`) and must pass Context Admission Validation like any other untrusted input.
- [ ] RAG/memory architecture has been checked against the seven named patterns in `docs/extracted/genai-data-security-best-practices.md` Chapter 6 — retrieval-time ACL enforcement, indexing governance, chunk-metadata envelopes, query firewalling, source trust tiering, ingestion-time injection defense, and output grounding/citation — at minimum reaching Tier 1 (Foundational) for each.
- [ ] Vector store and embedding security has been checked against the seven named patterns in Chapter 7 of the same document, at minimum reaching Tier 1 (Foundational) for each.

## D. Memory Persistence & Anti-Poisoning (`KC4`, `ASI06`)

- [ ] Memory/RAG entries have an explicit **TTL/decay** policy — stale or unverified entries expire rather than accumulating indefinitely.
- [ ] Unverified agent self-output is never automatically re-ingested into the RAG index or long-term memory store (anti-bootstrap self-poisoning).
- [ ] Where re-ingestion of agent-produced content is a legitimate requirement, HMAC integrity checks are paired with **semantic validation** — integrity alone does not catch a legitimately-written but semantically malicious ("sleeper") payload.
- [ ] Cross-tenant and cross-session vector "bleed" is included in test coverage, not just assumed away by the RBAC namespace design in Section C.

## E. Inference Lineage & Auditability (`CONTROL-009`, `010`)

- [ ] Inference requests/responses are logged with enough **data-lineage** detail to reconstruct, per request: which model/version served it, which retrieved documents (with provenance) were in context, and which identity/session initiated it.
- [ ] Lineage logs are structured to serve as the auditable evidence artifact UCF controls require (`templates/ucf-control-config.yaml`) — not an afterthought bolted on for incident response only.
- [ ] Drift detection exists for silently-updated hosted models (Section A) and for embedding-model changes that would invalidate existing vector-store distances without triggering a visible failure.

## F. Teaching Anchors

Ground these controls in concrete failure modes: a hosted `KC1` provider's retention/training policy determining whether confidential RAG context leaks into a future model generation (Section A); missing vector RBAC namespaces causing cross-tenant document leakage through similarity search (Section C); a poisoned, unverified RAG document silently steering agent behavior without ever touching the "code" (`ASI06`, Section D). Full detail in `docs/extracted/owasp-asi-top-10.md` and `docs/extracted/owasp-securing-agentic-v2.md`.
