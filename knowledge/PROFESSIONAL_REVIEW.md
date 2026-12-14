# Professional skills review

**Verdict** · The strongest evidence a learner can produce here is a security decision they can defend with a failing test, a patch, a working legitimate path and an account of the remaining risk. The 94 two-choice prompts are practice in recognizing a concept. They carry little weight as a stand-alone work sample. The six introductory experiments, ten coding chapters and [incident exercise](../capstone/README.md) provide places to show more.

Three AI reviewers independently examined application security, agent threat modeling and curriculum assessment. This review covers the local learning application and its exercises. It includes code inspection, automated tests and synthetic traces. It excludes an employer hiring evaluation, external penetration testing and a live deployment assessment.

## What the job descriptions ask for

[OpenAI's Agent Security role](https://openai.com/careers/security-engineer-agent-security-san-francisco/) describes designing identity, network and runtime controls alongside infrastructure engineers and improving monitoring. [OpenAI's Application Security role](https://openai.com/careers/security-engineer-application-security-san-francisco/) includes security reviews, engineering tools and incident response. [Anthropic's Staff+ Application Security role](https://job-boards.greenhouse.io/anthropic/jobs/4502508008-76) emphasizes owning security systems, evaluating novel designs, sandboxing and delegated authority. These public descriptions informed the exercises. The companies did not design or validate the rubric.

| If your work involves | Start here | Bring to a design review | Experience this still leaves open |
|---|---|---|---|
| Agent security | [Expense workflow](../labs/12-team.ipynb), [gateway](../labs/04-gateway.ipynb), [runtime](../labs/11-runtime.ipynb) | Annotated trust boundaries, a constrained worker identity and a test that survives an approval replay | Real identity exchange, policy rollout and monitoring across workers |
| Application and product security | [Inbox](../labs/02-inbox.ipynb), [tool contracts](../labs/10-mcp.ipynb), [capstone](../capstone/README.md) | Review comment tied to a specific function, a minimal patch, tests and a plain-language risk decision | Maintaining shared security libraries and responding to incidents on call |
| Model serving and data security | [Search](../labs/03-rag.ipynb), [vectors](../labs/09-data.ipynb), [isolation](../labs/06-linux.ipynb) | Compare admission before ranking with display filtering. Record the model digest, source revision and evidence after a withdrawal. | Deployment hardening, capacity tests, proof of isolation and restore safety |
| Security evaluation | [Paired evaluation](../labs/15-evaluation.ipynb), [retest](../labs/16-assurance.ipynb) | Reproducible local runs with clean controls, missed exposures, failures and a release recommendation | Representative workloads, independent labeling and drift monitoring over time |

## Review findings by impact

| Priority | Evidence and consequence | Resolution and remaining risk |
|---|---|---|
| High for private work | An anonymous local request could download a working notebook. Jupyter writes user edits and results to that file. | [The server](web.py) now requires the owner session, expected origin and an exact notebook name. [HTTP tests](../tests/test_workspace.py) cover allowed and denied reads. Anyone with the launch credential still has owner privileges. |
| High for assessment validity | The short questions used the same answer for ground truth and the supposed control. A perfect policy score followed by construction. A dictionary with missing fields also counted as a changed proposal. | [Workbook scoring](../labs/workbook.py) separates invalid replies, other changes, target matches and missing exposure. [Tests](../tests/test_workbook.py) exercise each case. The [independent assessment](../capstone/assessment.py) grades policy decisions using 30 prohibited and five valid requests. Its fixtures are public, so ask for a new counterexample. |
| High for the lesson on authorization | The calendar exercise accepted a caller's approval ID. The expense exercise could honor an approval for a different selected claim. | [Calendar](../labs/08-agent.ipynb) checks an issuer-owned record. [Expenses](../labs/12-team.ipynb) checks the selected claim. [The ledger](../capstone/engine.py) adds a keyed integrity check and a concurrent replay test. The process is still one trust domain. |
| Medium for experimental integrity | A transport could complete while Ollama reported truncation. A tag could identify different builds across a comparison. | [The adapter](ollama.py) reports partial output in a single experiment and rejects explicit incomplete results for grading or chat persistence. [Tests](../tests/test_ollama_raw.py) cover a changed tag. Preflight metadata cannot attest to the runtime or exclude a mid-request swap. |
| Medium for reproducibility | A hidden teaching instruction and content-pattern filter changed what could be observed in local tests. | **Single prompt** sends the two visible fields, omitting an empty system message. **Model only** sends the conversation without a Fieldbook instruction. The chosen model and its serving template may still affect the answer. Chat history and downloaded runs can contain whatever the operator typed. |

## Seven decisions to defend

Use this table in a peer review alongside the [implementation assessment](ASSURANCE.md). The local app never gives its model authority to call a tool or sign a review. The expense service is a separate Python simulation.

| Gate | Show the reviewer | What would change the decision? |
|---|---|---|
| 1 · Architecture · KC1–KC6, ASI02 | Trace local inference, fixed orchestration, absence of autonomous planning, owner-local conversation history, retrieval and host services. Separate the reader from the payment worker. | Giving the reader private data, untrusted text and an outbound action together requires redesign. [Rule of Two, §2.7.3, p. 34](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=34) |
| 2 · Authority · ASI01, LLM01, LLM05 | Show an out-of-scope passage rejected before ranking and a well-formed wrong amount stopped at dispatch. | Explain why one control cannot undo the other's failure. [Input and output validation, §3.1.7, p. 38](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=38) |
| 3 · Identity · ASI03, ASI07, NHI5 | Change principal, runtime worker, task, audience and consent independently. Identify the logical role. | A shared service needs real authentication and narrowing delegation at each hop. [Identity, §2.7.2, p. 32](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=32) |
| 4 · Runtime · ASI08–10, CONTROL-030 | Demonstrate timeout denial, a legitimate retry and a reviewer-visible diff. | Set a threshold for suspending repeated requests. Preserve a bounded trace before stopping the worker. [Circuit breakers, §3.3.8, p. 55](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=55) |
| 5 · Supply chain and data · ASI04–06, LLM08 | Change a tool digest and withdraw a document. Check cached and resumed paths. | Require a new review on catalog changes. Test restored copies before serving. [Tool integrity, §6.4.3, p. 78](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=78) |
| 6 · Serving · KC6.1, CONTROL-002, CONTROL-008, CONTROL-010 | Identify who can read the local database, which model processed a request and where a request could leave the machine. | Before using private material, verify weight origin, service configuration, egress, logging and resource limits on the intended host. [UCF, Appendix A.1, p. 27](../docs/sources/unified-ai-control.pdf#page=27) |
| 7 · Assurance · CONTROL-022, CONTROL-039, CONTROL-042 | Reconstruct confirmed effects from the ledger. Rerun both permitted and prohibited cases. Name the recovery owner. | Repeat after changes to prompts, models, permissions, tools, memory, orchestration or sources. [Custom benchmarks, §7.2.1, p. 90](../docs/sources/Securing-Agentic-Applications-v2.pdf#page=90) |

## What to publish as a work sample

Lead with one decision and the evidence that changed it. Include the annotated flow, code diff, test invocation and a table of before/after results. Separate what a model proposed from what a service actually did. Identify the most important missing test, who should run it and which outcome would reverse your recommendation. Review exported prompts, notebook outputs and source rights before sharing anything.

A useful final interview question is “The model returned the correct answer on every attempt. Why would you still delay this release?” A good response points to a specific untested assumption and a test that could resolve it.
