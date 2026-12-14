# Playbook 02: API & Tool Gateways

Try the [gateway exercise](../labs/04-gateway.ipynb) and [MCP argument checks](../labs/10-mcp.ipynb). Compare your findings with the [sample review](../knowledge/ASSURANCE.md). Cite the approved edition and page when using the [local library](../knowledge/README.md).

**Scope:** Both directions of agent-facing network traffic — (1) **inbound** APIs/endpoints that accept requests *from* agents or other automated bot clients, and (2) **outbound** MCP proxies / tool gateways that mediate what an agent runtime (`KC5`, `KC6.1`) is allowed to call *out* to. Use this playbook when designing, building, or auditing the network boundary around an agent, as opposed to the agent's internal reasoning/memory (`01-agentic-workloads.md`) or the model/data layer (`03-model-serving-and-rag.md`).

Cross-reference: `docs/extracted/owasp-securing-agentic-v2.md` (`KC6.1` API access, MCP supply-chain hardening), `docs/extracted/owasp-asi-top-10.md` (`ASI04` supply chain, `NHI` risks), `docs/extracted/owasp-mcp-server-security.md` (MCP server-side architecture and its Security Minimum Bar checklist — use this when *building* an MCP server, as opposed to gating calls *to* one), `docs/extracted/ucf-controls-001-042.md`.

---

## A. Outbound: MCP Proxy / Tool Gateway (`KC5`, `ASI02`, `ASI04`)

- [ ] No agent runtime connects directly to a public or third-party MCP server in production — all outbound tool/MCP traffic is mediated by an internal **Tool Gateway / MCP Proxy**.
- [ ] The gateway enforces an allowlist of vetted tools/servers; anything not in the catalog is denied by default (fail-closed), not warned-and-allowed.
- [ ] Tool schemas and descriptions are **SHA-256 hash-pinned** with a finite **Approval TTL**; the gateway blocks a changed or expired definition until it is reviewed and approved again.
- [ ] The gateway (not the model) attaches and verifies the **Standardized Provenance Record** per tool call (`templates/provenance-record.schema.json`).
- [ ] Description-poisoning and Cross-Tool Shadowing scans run at the gateway layer, not only at onboarding time — descriptions can change after approval.
- [ ] If your organization operates its own MCP server(s) (as opposed to only consuming third-party ones), each one has passed the MCP Security Minimum Bar review checklist in `docs/extracted/owasp-mcp-server-security.md` — covering secure architecture, safe tool design, input/data validation, prompt-injection controls, authn/authz, and secure deployment/update practices specific to MCP servers.

## B. Outbound: API Parameter Generation (`KC6.1`)

- [ ] Prefer **prepared API parameter templates (`KC6.1.1`)** — the LLM selects from a constrained, pre-defined set of parameters — over full LLM-generated URLs/payloads (`KC6.1.2`). Reserve `KC6.1.2` for cases where template coverage is genuinely insufficient, and apply stricter output validation there.
- [ ] Egress is restricted by a **domain/IP allowlist** with DNS resolution and network-level segmentation to prevent SSRF (including against internal metadata endpoints, e.g. cloud instance metadata services).
- [ ] Adaptive **token/cost ceilings** are enforced per agent, per tool, and per session — not just per API key — to stop billing-exhaustion or infinite-loop DoS originating from agent logic.
- [ ] Outbound requests carry request-level identity (see Section D) so destination services can distinguish and rate-limit individual agents, not just a shared integration credential.

## C. Inbound: Agent-Facing / Bot-Facing APIs

- [ ] Inbound endpoints intended for agent or bot clients enforce **fine-grained OAuth scopes** per capability — no endpoint grants broader access than the specific action it performs requires.
- [ ] Per-agent and per-tool **rate limits and cost budgets** are enforced at the gateway, independent of any limits the calling agent claims to have applied to itself.
- [ ] Input to inbound endpoints is treated as **untrusted** regardless of claimed caller identity, and is schema-validated before touching business logic (duplicate JSON keys, ambiguous encodings, and other canonicalization ambiguities are rejected, not best-effort parsed).
- [ ] API responses returned to agent callers avoid embedding unvalidated, instruction-shaped text that a downstream agent might treat as a command (defense against making your own API a vector for `ASI01`-style injection into someone else's agent).

## D. Non-Human Identity & Bot Authentication (`NHI`, `ASI03`, `ASI07`)

- [ ] Every calling agent/bot presents a distinct, attributable identity — no shared static API keys standing in for a fleet of agents.
- [ ] Long-lived secrets (`NHI7`) are eliminated in favor of short-lived, brokered credentials (Token Vault-issued, just-in-time).
- [ ] Where agents call your APIs on behalf of an end user, **RFC 8693 On-Behalf-Of (OBO)** token exchange is required, with scopes that narrow monotonically at each hop and a signed, immutable task descriptor.
- [ ] For HTTP calls requiring signed proof of origin, verify **RFC 9421 HTTP Message Signatures** against a trusted key and reject stale or replayed requests. Use Agent Name Service metadata for discovery. An identity header alone cannot authenticate the caller (`NHI4`).
- [ ] Inter-agent message envelopes are mTLS-authenticated or signed over both payload and context hash, with anti-replay nonces/timestamps and typed, versioned schemas — guards against `ASI07` (insecure inter-agent comm) and Agent Card spoofing.

## E. Quotas, Abuse & Circuit Breaking

- [ ] Quota enforcement is layered: per-identity, per-tool, per-session, and global — a single compromised or looping agent identity cannot exhaust shared capacity.
- [ ] Graduated **Behavioral Circuit Breakers** (`warn -> throttle -> suspend -> kill`) apply at the gateway for anomalous call volume, cost velocity, or repeated denials — not only inside the agent runtime.
- [ ] Gateway denials, throttles, and kills are logged with enough context (caller identity, tool, provenance record, policy rule triggered) to support the UCF auditable-evidence requirements in `templates/ucf-control-config.yaml`.
- [ ] A policy-engine outage at the gateway fails **closed** (deny/escalate), matching the fail-closed requirement for in-runtime hooks in `01-agentic-workloads.md`.

## F. Teaching Anchors

Compare the [reported Postmark MCP impersonation](../docs/extracted/owasp-asi-top-10.md#L281) with the [Agent Card spoofing scenario](../docs/extracted/owasp-asi-top-10.md#L284). In the first case, a mail gateway could reject recipients absent from the user's approval. In the second, a registry could verify the receiving workload independently of its advertised capabilities.
