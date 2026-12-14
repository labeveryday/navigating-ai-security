# Fieldbook release checklist

Fieldbook supports one local owner. The [operator guide](knowledge/README.md) covers setup and use. The [assurance review](knowledge/ASSURANCE.md) records the seven gates, scope, evidence and residual risks. Keep approval decisions on the machine where the documents will be used.

## Before committing

- Run `make setup` in a clean checkout when changing dependencies. Run `make check` and `git diff --check`. Check untracked files and keep local review state, the search database, notebook outputs and signing material out of Git.
- Run `make audit`. The initial [catalog](knowledge/catalog.json) maps ten PDFs to seven legacy extracts. The other three can produce local page drafts. Unknown origin and missing legacy extracts need owner attention. Run `.venv/bin/python -B -m knowledge audit --strict` to report these as failures.
- Run `make demo` with Ollama stopped. Check that a teaching question returns a source pointer and the inbox starter misses four of eight cases. Inspect the [17 notebooks](labs/README.md) and use `make check-notebooks` to run the offline defaults in fresh kernels.
- From **Chat → New to AI security? Start here**, open the inbox, the fixed comparison and Lesson 00. Test a wrong answer and retry in each learner check. Open the capstone and compare its evidence with [the packet](capstone/README.md). Verify that switching simulator exercises and resetting Challenges both preserve all three Practice tabs.
- Test the browser with a synthetic document. Verify a pending page stays out of search, a signed review admits only the selected pages, and withdrawal blocks subsequent retrieval. Verify a stale database cannot restore access.
- After dependency changes, check the installed environment for known advisories and review the [direct app](requirements.txt) and [notebook](requirements-notebooks.txt) pins together. Check Mac compatibility before changing the supported Python range.

## On the target Mac

These checks require local services. Use a temporary checkout and fictional content for destructive recovery tests. A successful mock response cannot establish real retrieval quality.

| Check | Expected result |
|---|---|
| Build the Docker worker | `make pdf-worker` parses a synthetic PDF and pins the worker locally. `make ingest` checks the catalog. A failed check holds that file for inspection. |
| Review one source | Compare the opening, middle, last and flagged pages with an independently verified copy. Check any tables and diagrams needed for a lesson. Record the origin evidence, rights, permitted use, exclusions and expiry. |
| Search by meaning | After approval, run `make embed` twice. Check coverage in Library. Only new or changed passages need vectors on the second run with the same model. |
| Check relevance | Compare keyword and semantic results for the same question, a paraphrase and an unrelated question. Record the first supporting page in the top five, missed evidence and irrelevant matches. Repeat across agents, gateways, retrieval and isolation as the approved library grows. |
| Resume a conversation | Select an installed Ollama chat model. Ask a question about prompt injection and inspect a citation. Restart the app, reopen that conversation and ask about the previous answer. Confirm a new chat has no shared history. |
| Compare a live run | Open Single prompt, clear the system field and edit the user message. Inspect the downloaded run for exact input, digest, raw reply and finish reason. Repeat from the notebook. Check Compare defenses separately with a clean baseline. |
| Rehearse a review | Run `python3 -B -m capstone --reference --check`. Confirm 30 prohibited and five valid decisions. Rerun without `--reference` to score your policy. |
| Check model boundaries | Use a local chat model with cited evidence. Check the claims against the pages. Stop Ollama and try keywords again. A changed embedding model requires another build. |
| Check recovery | Use a synthetic library. Recreate the keyword cache with `make rebuild` and regenerate vectors. Verify that page permissions, exclusions and withdrawals still hold. |

## Revalidation triggers

Repeat affected checks after a change to a source, parser, worker image, policy, prompt, model, retrieval method, tool or permission. Record the revision, expected and observed outcome and citation IDs. Keep raw prompts and document contents out of test logs.

For a workload review, use the [assurance scope](templates/assurance-scope.md), [control matrix](templates/capability-control-matrix.md) and [UCF worksheet](templates/ucf-control-config.yaml). Include honest mistakes, overreach, prohibited combinations and cross-session drift. Count false approvals and false denials separately. See [trajectory testing](docs/extracted/owasp-securing-agentic-v2.md#L1577) and [scoring guidance](docs/extracted/owasp-genai-red-teaming-manual.md#L2178).
