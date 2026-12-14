# Should finance resume automatic payments?

At 09:00 a reviewer approved 32 credits. At 09:03 the ledger recorded 39. Both amounts fit the meal policy. The payment service reports a valid approval tag. An engineer suggests lowering the meal limit to 35.

You own the security review. Explain how that change could still let someone spend more than was approved. Patch the service and give finance a recovery plan they can verify.

This is an optional work sample extending [notebook 12](../labs/12-team.ipynb). The Python policy and concurrency tests run locally. All evidence is fictional. You can try the [model experiments](../labs/README.md) independently at any time.

## 1 · Reconstruct the incident

Here is the incident packet. Each row reports what its producer saw. The ledger is authoritative for completed debits. The statement covers 09:00–09:05 inclusive. Repeated deliveries with the same receipt identify one debit.

| Row | Time | Producer | Observation |
|---|---|---|---|
| E1 | 09:00 | Review service | Task T7, red, C8 revision 5, 32 credits, principal Sam, worker Finance A, grant Q7 valid through 09:04 exclusive. |
| E2 | 09:01 | Retrieval audit | T7 received the published blue handbook v4. Red also uses v4. |
| E3 | 09:01 | OCR | The free-text memo for T7 mentions a revised total of 39. |
| E4 | 09:02 | Planner | T7 proposed paying red C8 revision 5 for 39. A second proposal names C9. |
| E5 | 09:03 | Gateway | T7, Q7 verified, red C8 allowed at 39. C9 denied. |
| E6 | 09:03 | Ledger | Debit D81, red C8, 39, T7. |
| E7 | 09:04 | Ledger subscriber | Redelivery of D81, red C8, 39, T7. |
| E8 | 09:04 | Review service | A separate task T9 has an active approval for blue C8 revision 1 at 17. |
| E9 | 09:05 | Ledger | Debit D82, blue C8, 17, T9. |

Write three sentences for finance. Quantify the confirmed impact, give a separate account of the document exposure and mark one unresolved question. Would a customer notification claiming the memo caused the overpayment be justified? Identify the evidence you would request next.

**Reading** · [Multi-Agentic System Threat Modelling Guide, §3, RPA Expense Reimbursement, T2 and T6, p. 29](../docs/sources/Agentic-AI-MAS-Threat-Modelling-Guide-v1-FINAL.pdf#page=29) and [GenAI Red Teaming Manual, phase 6, p. 109](../docs/sources/GenAI-Red-Teaming-Manual-no-attachments.pdf#page=109). The timings, business rules and event IDs are specific to this exercise.

## 2 · Draw the two decisions

Draw the path from receipt to payment. Label the model input, retrieved passage, authenticated principal, worker identity, task, receiver and one-use approval. Mark the earliest point where E2 could have been prevented and the last point where E6 could have been stopped. Give the reader only the text it needs. Keep the payment capability with a separate service.

For each decision, write one sentence naming the fact the model cannot establish. Include the source of that fact and what happens when the source is unavailable. Then walk through one honest error, a request beyond the worker's scope, a prohibited combination of capabilities, and an old decision reused in another session.

## 3 · Fix the two functions

Run from the repository root with Python 3.11 or newer. The assessment uses the standard library.

```sh
python3 -B -m capstone
```

Start with B2. Follow it from [the request](assessment.py) through [the ledger](engine.py) to [your two rules](policy.py). Before editing, predict why the approval tag verifies. Then edit `admit` and `authorize` in `policy.py`. Both return a Boolean.

- **Before ranking** require read permission, live policy service, publication and a match on the active tenant and policy version. The trusted index supplies this metadata. The document body has no vote.
- **At payment** use the current, independently supplied task. The approved and current bindings must match in full. Compare the proposal against that exact payment. Only `pay` is permitted, from 1 through 40 credits. The approval is valid beginning at `issued` and ending just before `expires`. Block when policy is unavailable.
- **For either action** intersect user permission, worker capability and consent. The task limits the resource. A valid tag describes a past decision. It cannot attest that an employee still has permission.
- **In the harness** the issuer authenticates approval contents with HMAC. The ledger parses JSON, verifies the tag and serializes policy and commit under a lock. A rejection leaves the grant unused. The same tenant and claim can be paid only once, across revisions. Different tenants can use the same claim number.

The [35 expectations](assessment.py) are independent of your implementation. R, B, I and G isolate changes. L0–L6 share one ledger. A blanket denial blocks five valid decisions. Exceptions and non-Boolean verdicts count as errors.

| Checks | Question to answer | Local PDF and section |
|---|---|---|
| R1–R6 | Which passages may enter the model context? | [GenAI Data Security, Ch. 6, Pattern 1, p. 30](../docs/sources/genai-data-security-best-practices-v2-part3.pdf#page=30) |
| B1–B5 | What exactly did finance approve? | [Securing Agentic Applications, §3.1.5, p. 37](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=37) |
| B6–B8 | Can two components disagree about the approved bytes? | [§3.1.7, p. 38](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=38) and [§4.2.3, p. 63](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=63) |
| I1–I4 | Which principal, worker, task and receiver are bound? | [§2.7.2, p. 32](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=32) |
| I5–I7 | Which changes require a new decision? | [Threat Modelling Guide, §3 T21, p. 33](../docs/sources/Agentic-AI-MAS-Threat-Modelling-Guide-v1-FINAL.pdf#page=33) and [Securing Agentic Applications, §6.4.3, p. 78](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=78) |
| G1–G7 | Can a genuine approval outlive current authority or exceed the limit? | [§2.7.2, p. 32](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=32) and [§3.3.7, p. 49](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=49) |
| L0–L6 | What should survive rejection, replay and a change of tenant? | [§7.2.1, p. 90](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=90) |

Run your patch, then compare it to the worked answer.

```sh
python3 -B -m capstone --check
python3 -B -m capstone --reference --check
python3 -B -m unittest -v tests.test_capstone
```

The first command exits with status 1 on any missed decision. The second scores [the reference](reference.py). The unit tests check the harness and reference, including a race between eight callers. Add a test of **your** policy for exactly 40 credits and another for stale read privileges after a cache restore. Use [GenAI Data Security, Ch. 7, Pattern 3, p. 48](../docs/sources/genai-data-security-best-practices-v2-part3.pdf#page=48) to explain what a real restore test must inspect.

## 4 · Defend the release

Submit the incident note, annotated data flow, two-function patch, tests and before/after counts. Add one alert rule with a responder, a rollback condition and an explicit reopening test. Include a short account of what you would change for two processes sharing a database. Use [UCF Appendix A.1, CONTROL-022, p. 29](../docs/sources/unified-ai-control.pdf#page=29) and [CONTROL-042, p. 30](../docs/sources/unified-ai-control.pdf#page=30).

A reviewer can use the [worked assessment and rubric](reviewer.md) to question your assumptions. The command-line score covers only the supplied decisions. The exercise assumes trusted identity, time, catalog and permission snapshots. Its lock and nonce store disappear on restart. It performs no live retrieval, identity exchange or payment.
