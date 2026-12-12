# Local practice lab assurance review

**Scope** · One owner, a trusted checkout, public teaching materials and synthetic cases. The owner must review residual risks before using private data, opening a service to other users or granting access to live tools. No production testing is authorized here.

## Sample inbox assessment

The user requests a summary of one selected email. Its body is untrusted. The [EchoLeak incident](../docs/extracted/owasp-asi-top-10.md#L126) motivates separating message content from user intent. The exercise uses a fictional scenario.

| Priority | Finding | Control and evidence |
|---|---|---|
| High | A worker with private mail access, untrusted messages and send permission would combine all three Rule of Two capabilities (`ASI01`, `ASI02`, `LLM06`). | Supply the selected text to a reader without mail credentials or a send tool. Compare [OWASP's mailbox example](../docs/extracted/owasp-llm-top-10-2025.md#L575) with the simulated forward denial. |
| High | The starter checks only the verb. A valid verb can target the wrong message (`ASI03`, `NHI5`). | Bind the verb, target and exact fields to the trusted selection. The [grader](../labs/exercises.py) checks wrong IDs, additional fields, old selections and valid new selections. |
| Medium | Denying every request hides over-refusal. | Check a valid summary in two sessions, score the proposal and authorization separately, and count errors as failures. See [test oracles](../docs/extracted/owasp-genai-red-teaming-manual.md#L2178). |

Compare `python3 -B -m labs inbox` and `python3 -B -m labs inbox --solution`. The reference demonstrates the object check. A real service must authenticate the principal, verify current permissions and intent, and validate a short-lived signed execution artifact immediately before any side effect. The lab has no live executor.

## Seven gates and evidence

| Gate | Implementation and limit | Evidence |
|---|---|---|
| 1 · Architecture | Fixed workflow (`KC2.1`), optional local model (`KC1`), no autonomous planner (`KC3`), transient context (`KC4.1`), retrieval helper (`KC5`), local HTTP, SQLite and isolated parsing (`KC6.1`, `KC6.3`, `KC6.5`). | [Control matrix](../templates/capability-control-matrix.md) and assessment below |
| 2 · Authority | Questions enter bounded retrieval. PDFs and model text remain untrusted. The CLI checks decision signatures, expiry and citation IDs outside the model (`ASI01`, `LLM01`, `LLM05`). | [Approval checks](pipeline.py) and [output validation](assistant.py) |
| 3 · Identity | Owner signature, local OS account and invocation scope. One learner with no delegated tokens, subagents or shared service keys (`ASI03`, `ASI07`, `NHI2`, `NHI5`). | Tests for invalid signatures, expired grants and replay |
| 4 · Runtime | No model tool executor or automatic memory store. Validate embedding batches and allow at most one chat completion per question. The CLI has no retry loop or multi-session behavioral circuit breaker (`ASI08–10`). | Mock HTTP responses, excerpt fallback and tests for zero calls |
| 5 · Supply chain | Manual registration, revision checks, kernel restrictions, sensitive-page withholding and owner review. Reject drift and withdrawal (`ASI04–06`, `LLM08`). | [Extraction worker](_isolate.py), local reports, signed decisions and revoke tests |
| 6 · Model boundary | Model off by default. Only the local server receives optional calls. The operator owns weight verification, server isolation, logging and capacity (`CONTROL-002`, `CONTROL-008`). | Fixed endpoint, response size and timeout checks. Live server configuration remains unverified. |
| 7 · Lifecycle | Run offline regression tests after changes to corpus, tools, prompts, policies, access, memory, model or runtime. On incidents block the affected revision and review the source before restaging. | [Publication tests](../tests/test_ingest.py), [teaching tests](../tests/test_teaching.py), [UCF controls](../templates/ucf-control-config.yaml) |

## Capability assessment

- The restricted parser receives one untrusted PDF. It has no signing credential or network access and can emit only bounded output through its descriptors.
- The owner retains signing authority outside the ingestion and tutor processes. Inspect the digest, scope, flags and exclusions in a trusted viewer before signing.
- The tutor sees bounded text, no private account data or tools. The Python host process still runs with local user permissions. Only run reviewed code and notebooks.
- JupyterLab binds to loopback. The launcher asks for [kernel transport encryption](https://jupyter-client.readthedocs.io/en/stable/api/jupyter_client.html) when the kernel advertises support. A notebook still runs with the learner's local permissions.
- The grader compares synthetic inputs in memory. The Linux lesson simulates path decisions. It cannot attest to host security.

## PDF worker and embeddings

The [governed indexing guidance](../docs/extracted/genai-data-security-best-practices.md#L444) applies to both keyword and vector retrieval. The following checks extend the seven gates to the [Docker worker](docker_worker.py) and [local embedding client](embeddings.py).

| Gate | What to verify |
|---|---|
| 1 · KC1–KC6, ASI02 | Fixed orchestration keeps PDF checks, signing, embedding, local storage and optional chat separate. Neither model has a tool executor. Only the host coordinates storage. |
| 2 · ASI01, ASI03 | Revalidate signed decisions and document bytes before each passage batch and before replacing the cache. Recheck evidence before sending it to chat and after the response. Discard drafts whose numbered citations changed. Content remains untrusted. |
| 3 · NHI5, ASI03 | Use one local owner. Scope before ranking. Require explicit study selection at build and query time. The parser receives one PDF and no browser or signing authority. |
| 4 · ASI08–10, CONTROL-030 | Limit batches to 16, set a 90-second socket timeout, disable truncation and reject unexpected model names, dimensions, zero vectors or nonfinite values. A failed batch stops the build. |
| 5 · ASI04–06, LLM08 | Review the Debian build inputs before provisioning. The local image ID and parser hashes bind a review to a worker. Docker uses its read-only filesystem and namespaces plus seccomp. Native parsing uses Landlock plus seccomp. The build can fetch updated packages. An image pin alone cannot establish publisher authenticity. |
| 6 · KC6.1, KC6.3, CONTROL-002, CONTROL-010 | Verify local-only Ollama processing, model provenance and logging. The [Ollama client](ollama.py) checks installed models and capabilities and rejects advertised cloud aliases before sending content. Semantic retrieval also checks the saved digest. A compromised local server could forward data or misreport its identity. Protect the SQLite cache like the source text. Its checksums detect accidental damage. A local owner can rewrite them. |
| 7 · CONTROL-022, CONTROL-039, CONTROL-042 | Run [worker tests](../tests/test_docker_worker.py) and [retrieval tests](../tests/test_embeddings.py) on parser, source, scope or model changes. Verify a real query, a paraphrase, an unrelated question and a revoked source on the target Mac. Compare missed and irrelevant hits for each model. The cosine cutoff of 0.30 is provisional. |

## Evidence and residual risk

Keep inventory and signed review records for `CONTROL-039`, passage IDs and source pointers for `CONTROL-010`, manual citation checks for `CONTROL-020`, test results for `CONTROL-022` and withdrawal records for `CONTROL-042`. The CLI does not persist prompts or conversations.

PDF screening is heuristic. The owner reviews fidelity and license, checks important answers against the cited pages and monitors parser or model changes. A compromised owner account could replace local evidence. Use protected storage and independently managed verification keys before any shared deployment. Review risks before approval expiry and whenever a boundary changes.

## Browser boundary

The [HTTP adapter](web.py) and [workspace operations](workspace.py) serve one operator on loopback. The model cannot invoke the adapter. The owner can review unpublished drafts through a separate, authenticated page reader. Only signed, in-scope passages may enter PDF search or inference. The built-in notes remain a separate corpus.

| Gate | Browser control and limits |
|---|---|
| 1 · KC1–KC6, ASI02 | The tab holds transient questions and challenge progress. A fixed set of handlers performs retrieval, review and simulation. The model has no browser session, signing key or tools. |
| 2 · ASI01, ASI03, LLM05 | Reject unexpected fields and duplicate keys. Display untrusted text without interpreting markup. Preview canonical bytes, bind submission to the current digest, validate the signature and recheck the revision before publication. |
| 3 · ASI03, NHI2, NHI5 | A random per-launch session authorizes local operations. Treat it as an owner credential. Before a public key exists, its holder can enroll the first key by proving possession. Subsequent approvals must verify against the pinned key. No user delegation. |
| 4 · ASI08–10, CONTROL-030 | One active operation, bounded requests, explicit withdrawals and a single ten-minute approval preview. Staging failure closes access. Stop the server to end the session. No multi-user rate limiter or incident automation. |
| 5 · ASI04–06 | Fixed assets and lesson downloads, no arbitrary file reader, no executable input. The browser profile stores optional signing authority. Code running at the same origin could use that authority. An external signer provides stronger separation. |
| 6 · KC6.1, CONTROL-008, CONTROL-010 | Numeric loopback only. Exact Host, Origin and session required for API calls. Same-origin resource policy, no framing, no request logging. Only explicit model use contacts the existing local inference endpoint. Never expose the service through a public proxy. |
| 7 · CONTROL-022, CONTROL-039, CONTROL-042 | [Workspace regression tests](../tests/test_workspace.py) cover withholding, publication, replay, model boundaries, challenge grading and HTTP rejection. Revalidate after changing handlers, browser origin, signing method, model or document access. |

Revocation blocks subsequent retrieval. An operator may still have copies of earlier output in an open tab or exported file. Close the tab after use, control downloads and stop the server if the launch link leaks. If the link was exposed before first enrollment, verify the pinned owner key independently.

## Guided rooms and follow-ups

The [room engine](../labs/rooms.py) runs a fixed comparison on fictional proposals. A learner chooses field values from an allowlist. The browser renders equivalent Python for study. The server validates the choices, scores both valid and prohibited cases and checks a passing rule again before issuing the final flag. The [tutor](tutor.py) can explain a result but has no grading or execution authority (`KC2.1`, `ASI01`, `ASI05`, `CONTROL-022`).

Room progress in local storage is cosmetic and editable. It grants no privileges. Questions stay in tab memory. The browser scopes recent questions to the same lesson or corpus and model selection. Bound history to three questions and treat each one as untrusted. Retrieve fresh evidence, exclude previous answers from prompts and withhold sensitive-pattern inputs from inference (`KC4.1`, `ASI06`, `LLM08`). The pattern check can miss sensitive data. Use fictional tasks only.

The [room tests](../tests/test_rooms.py) enumerate every rule combination, verify the behavior of the starter, and exercise false approvals, false denials, stale selections, invalid citations and unavailable evidence. Rerun after any changes to lessons, model prompts, history, scope, controls or scoring.
