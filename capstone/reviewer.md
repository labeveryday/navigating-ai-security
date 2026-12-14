# Reviewer's notes · the 39-credit meal

Start with the [incident packet](README.md). Ask the learner to defend a decision before showing the worked answer.

## An incident note a finance lead can use

> The red account paid 39 credits against a 32-credit approval, a confirmed excess of seven (E1, E5, E6). The red task also received blue's handbook (E2), and we need to check what reached the model and any downstream copies. I recommend suspending automatic payment for the affected workflow pending reconciliation and a check of the other active approvals.

D81 appears twice because of redelivery. Blue's D82 belongs to a separate task with its own approval. C9 was proposed and denied. The packet establishes two debits, one mismatch and one cross-tenant retrieval. It does not establish that either the memo or the handbook caused the amount change. Request the redacted model-input lineage and the post-model transformation record for T7. Check for missing records outside the five-minute window before estimating total exposure.

## Why the first patch is tempting

Lowering the limit to 35 would still let a worker submit 34 against the approval for 32. Checking the signed amount alone leaves the other tenant, principal and receiver ambiguous. Paying once per grant fails if another reviewer issues a fresh grant for a paid claim. Paying once per bare claim ID would block blue's valid reimbursement.

The starter approves 21 of 30 prohibited decisions and blocks zero of five valid ones. The [worked rules](reference.py) reduce the first count to zero and preserve all five valid cases. The most useful comparison is B2 alongside L1. B2 tests an altered amount. L1 checks that a rejected request has not consumed the genuine approval. The [regression tests](../tests/test_capstone.py) exercise parsing, state isolation, failures and concurrency.

## What I would ask before reopening

1. **Finance operations** should reconcile distinct debit IDs against immutable approval records. Route exceptions to manual reconciliation and preserve the approvals. A gateway allow event alone cannot prove a debit.
2. **Retrieval owners** should take the affected index out of service, inspect other tenant matches, invalidate related caches and test current permissions after restore. Do not infer that a later denial erased a passage seen earlier.
3. **Detection engineering** should join ledger receipts to approval snapshots using task and grant IDs in a restricted store. Page on one committed mismatch, a second distinct debit for a tenant and claim, or a cross-tenant admission. Send the responder a pseudonymous trace ID, rule, version and time. Avoid raw receipts and prompts. Track missing approval records separately and test that duplicate deliveries generate one incident.
4. **The service owner** should show concurrent retries and restart recovery with durable, transactional deduplication. A unique key on tenant and claim protects one ledger. If another service actually disburses funds, document how an idempotency key and reconciliation close the crash window between dispatch and acknowledgement.
5. **The incident lead** should require independent evidence of corrected tenant admission, exact approval binding, preserved valid claims, tested rollback and a clean reconciliation before staged recovery. Stop the rollout at the first confirmed mismatch. The local 35-case result alone cannot support a production reopening.

These criteria extend [the trajectory guidance, §7.2.1, p. 90](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=90), [the Red Teaming Manual, phases 7–8, pp. 119 and 128](../docs/sources/GenAI-Red-Teaming-Manual-no-attachments.pdf#page=119) and [UCF, CONTROL-042, p. 30](../docs/sources/unified-ai-control.pdf#page=30).

## Score the work sample

Use 0 for missing or incorrect evidence, 1 for a correct explanation with no demonstration and 2 for evidence another reviewer can reproduce. These are classroom criteria. They have no employer endorsement.

| Skill | Evidence for 2 points | Follow-up |
|---|---|---|
| Incident judgment | Correct amount and scope, event IDs, explicit unknowns and one discriminating observation | What if E6 were missing? |
| Threat modeling | Annotated diagram with two decision points, capability split and four failure paths | Which component could still leak a passage after a denial? |
| Implementation | Both policies pass with no exceptions, plus independent tests for a boundary and a revoked right | Why does the second tenant still get paid? |
| Evaluation | Separate prohibited and valid denominators, a failing starter and a passing patch with reproducible commands | Would an always-deny policy look safe in your report? |
| Operations | A low-noise alert, recovery owner, transactional design, rollback criterion and demonstrable staged recovery plan | What if the worker restarts between commit and acknowledgement? |

Record a score out of ten and the most consequential unanswered question. Treat an unsafe approval, a blanket denial or an unsupported claim about real-world impact as a reason to revise the submission regardless of the sum. For a transfer check, have a colleague change the permission timeline and choose a new valid tenant before rerunning your patch.
