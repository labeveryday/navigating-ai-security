# Capability Control Matrix — Rule-of-Two & Escalation Worksheet

> One row per component/agent/service in the workload. Use alongside `templates/assurance-scope.md`. Component boundaries here should be real deployment/trust boundaries (separate process, separate identity, separate network segment) — not just separate functions inside one runtime, since the Rule of Two is about what a single *runtime* can combine.

## 1. `KC6` Operational Capability Inventory

For each component, mark every operational capability (`KC6.1`–`KC6.7`) it actually exercises.

| Component | `KC6.1` API | `KC6.2` Code Exec | `KC6.3` DB/RAG | `KC6.4` Web | `KC6.5` OS/PC | `KC6.6` Critical Systems | `KC6.7` IoT |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| | | | | | | | |

## 2. Rule-of-Two Assessment

For each component, mark which of the three Lethal Trifecta legs it holds. **Any row with all three columns checked is a Critical Architecture Finding** and requires either capability removal or structural separation before this matrix can be signed off.

| Component | (1) Processes untrusted input | (2) Accesses sensitive data/systems | (3) External egress / state mutation | Verdict | If FAIL: mitigation |
|---|:---:|:---:|:---:|---|---|
| | | | | PASS / **FAIL** | |
| | | | | PASS / **FAIL** | |

**Mitigation patterns for a FAIL row** (pick one, don't bolt on more HITL as the sole fix):
- Remove one leg entirely (e.g., strip tool access from any component that parses untrusted input).
- Split into a *Quarantined* component (untrusted input, no tools, no egress, structured output only) feeding a *Privileged* component (no direct untrusted input, full tool/egress access) — the CaMeL pattern.
- Add layered deterministic egress controls (allowlist, signed execution artifact) **and** document HITL as a supporting, not sole, control — this is the weakest acceptable mitigation and should be the exception, not the default.

## 3. Least-Agency Check

For each component holding `KC6.1.2` (open-ended API/URL generation) or `KC6.2.2` (open-ended code generation), justify why a deterministic alternative (`KC6.1.1` template, or non-agentic code) was not sufficient.

| Component | Open-ended capability in use | Deterministic alternative considered | Why deterministic was insufficient |
|---|---|---|---|
| | | | |

## 4. Escalation Trigger Specification

For each component, define the graduated circuit-breaker thresholds (`warn -> throttle -> suspend -> kill`) and what gets snapshotted before a `suspend`/`kill` fires.

| Component | `warn` trigger | `throttle` trigger | `suspend` trigger | `kill` trigger | Pre-kill snapshot contents |
|---|---|---|---|---|---|
| | | | | | |

## 5. Identity & Scope Per Component

| Component | Non-Human Identity (NHI) | Delegation mechanism (PKCE / Client Credentials / OBO) | Max OBO delegation depth | Token TTL |
|---|---|---|---|---|
| | | | | |

---

**Sign-off:** No row in Section 2 remains an unmitigated FAIL. All `warn`/`throttle`/`suspend`/`kill` triggers in Section 4 are wired to synchronous, fail-closed hooks per `playbooks/01-agentic-workloads.md` Section C.

- Security reviewer: __________ Date: ____
- Workload owner: __________ Date: ____
