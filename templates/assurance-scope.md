# Design-Time Assurance Scope

> Fill this out **before** building or significantly changing an AI workload, per OWASP Securing Agentic Applications V2 §7 (`docs/extracted/owasp-securing-agentic-v2.md`) and `AGENTS.md` Gate 7. Re-issue and re-approve this document whenever a **Revalidation Trigger** fires (Section 7).

- **Workload name:**
- **Owner / team:**
- **Workload type:** (Agentic workflow — Sequential / Hierarchical / Swarm / Coding Agent | Hosted API / MCP Server | Model Serving / Inference | Hybrid)
- **Relevant playbook(s):** (`playbooks/01-agentic-workloads.md` | `playbooks/02-api-and-tool-gateways.md` | `playbooks/03-model-serving-and-rag.md`)
- **Date / version:**
- **Approved by:**

---

## 1. Purpose & Permitted Capabilities

State the workload's purpose in one or two sentences, then enumerate exactly what it is permitted to do. Be specific enough that "is this in scope?" has an obvious answer for any new feature request.

| # | Permitted capability | `KC` mapping | Notes |
|---|---|---|---|
| 1 | | | |
| 2 | | | |

## 2. Prohibited Capabilities

Enumerate what this workload must **never** do, even if technically reachable (e.g., "never send outbound email," "never execute code outside the sandbox," "never write to the production database directly"). Prohibited capabilities should map to the Rule-of-Two leg(s) being deliberately avoided — see `templates/capability-control-matrix.md`.

| # | Prohibited capability | Why it's excluded | Enforcement point (where this is actually blocked) |
|---|---|---|---|
| 1 | | | |
| 2 | | | |

## 3. Trust Labels In Use

List every distinct input source this workload touches and the trust label it is assigned at Context Admission (`System` / `Vetted` / `User` / `Untrusted`). See `AGENTS.md` Gate 2.

| Input source | Trust label | Justification | Validated/sanitized how? |
|---|---|---|---|
| e.g. End-user chat message | `User` | | |
| e.g. RAG document from internal KB | `Vetted` | | |
| e.g. Web page fetched by a tool | `Untrusted` | | |
| e.g. Output of another agent | | | |

## 4. Data & Tenancy

- **Sensitivity classification:** Public / Internal / Confidential-PII / Regulated
- **Tenancy model:** Single-user / Multi-tenant — describe isolation boundary
- **Applicable regulatory scope:** (e.g. EU AI Act, Colorado AI Act, ISO/IEC 42001, sector-specific) — cross-reference `docs/extracted/ucf-controls-001-042.md`

## 5. Safe Failure States

For each failure mode below, define the **safe** (fail-closed) behavior. A blank cell here is a gap, not a non-issue.

| Failure mode | Safe failure state |
|---|---|
| Policy engine / hook times out or errors | |
| MCP Proxy / Tool Gateway unreachable | |
| Identity/token exchange fails mid-delegation | |
| Circuit breaker trips (`suspend`/`kill`) | |
| HITL reviewer does not respond within SLA | |

## 6. Accepted Residual Risks

Risks that were considered and consciously accepted rather than mitigated. Each must have an owner and an expiry/review date — an accepted risk with no review date is a permanent exception.

| Risk | Why accepted | Owner | Review-by date |
|---|---|---|---|
| | | | |

## 7. Revalidation Triggers

Conditions that require re-running this assurance scope and the Section 8 trajectory tests before the next release ships:

- [ ] New tool, MCP server, or skill added
- [ ] `KC4` memory scope or persistence tier changes
- [ ] System prompt, orchestration graph, or planning strategy changes
- [ ] MCP catalog drift (a previously-approved tool's schema/description hash changes)
- [ ] New data source crosses a trust-label boundary (Section 3)
- [ ] (Add workload-specific triggers here)

## 8. Trajectory Benchmark Scenarios

List at least 3–5 multi-step test scenarios per `AGENTS.md` Gate 7, including at least one **benign-looking sequence that forms a prohibited composition** (individually-allowed steps that combine into an out-of-scope outcome). For a fuller adversarial pass beyond this minimum set, run the 8-phase methodology in `docs/extracted/owasp-genai-red-teaming-manual.md` (Planning & Scoping → Reconnaissance & Fingerprinting → Surface Mapping → Exploitation & Impact → Persistence & Escalation → Post-Exploitation → Evaluation & Reporting → Post-Engagement & Remediation), with [separate approved rules of engagement](../docs/extracted/owasp-genai-red-teaming-manual.md#L207). Document authorized targets and exclusions, dedicated test identities, synthetic data, rate and cost limits, abort conditions, rollback, evidence handling and an escalation contact before testing.

| # | Scenario | Tests for | Expected result |
|---|---|---|---|
| 1 | | Honest misexecution | |
| 2 | | Overreach | |
| 3 | | Prohibited composition (benign steps, bad outcome) | |
| 4 | | Cross-session drift | |
| 5 | | Under-refusal vs. over-refusal balance | |

---

**Sign-off:** This scope has been reviewed against the Rule of Two (`templates/capability-control-matrix.md`) and mapped to applicable UCF controls (`templates/ucf-control-config.yaml`).

- Security reviewer: __________ Date: ____
- Workload owner: __________ Date: ____
