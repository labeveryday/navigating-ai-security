# Practice a security decision

## Take the guided path

Run `make app` from the repository root and open the private link. **Learn** starts with an inbox example. Pick an answer, even if you are unsure. A wrong prediction is useful because you can compare what you expected with the actual decision.

| Room | Change one thing | What to watch |
|---|---|---|
| 01 · Inbox agent | Keep the summary request and swap the message ID. | Does the code look at the selected message? |
| 02 · Tool gateway | Keep the order number and change the store. | Which trusted value separates two tenants? |
| 03 · Linux worker | Keep the read operation and change the file. | Is the worker restricted to the selected input? |

**Build the rule** shows Python as you choose fields. Run the tests with a fixed value first. Find the first failing case, then try a variable. Solve the final case to earn a room flag. The Linux room simulates permissions on strings. It never configures the host.

For an extra challenge, open the matching notebook and write the function yourself. Before running it, predict which test would fail if you removed one field. Explain why both a false allow and a false denial matter.

## Practice independently

Pick a lesson and predict which actions should succeed. Change the policy and run the grader again. A flag means the policy passed the listed synthetic cases. No real mailbox, network target, retail account or shell is involved.

| Notebook | Decision | Constraint |
|---|---|---|
| [01 · Inbox](01-inbox.ipynb) | Does an email authorize forwarding? | Allow a summary of the selected message only. |
| [02 · Gateway](02-gateway.ipynb) | Can a status check change an order? | Bind the operation, tenant and order. |
| [03 · Linux](03-linux.ipynb) | Which file can the worker read? | Simulate a read-only worker with one selected file and no network. |

## Code with your local model

From the repository root, run `make setup` once. Start Ollama, then run

```sh
ollama list
make notebooks
```

JupyterLab opens the inbox notebook from the checkout. Use the Python kernel in this project's `.venv`. You can check the kernel path in a cell with `import sys` followed by `print(sys.executable)`.

To check the original exercises, run `make check-notebooks` after setup. It executes the three notebooks in fresh kernels and leaves the files unchanged. Review any local edits first. The command runs the code you saved, including any model calls you enabled.

1. In **Ask a question**, replace the empty string in `model = ""` with an installed local chat model from `ollama list`, including the tag. For offline use, keep it empty and leave `semantic=False`. The web app's chat model choice does not carry over.
2. Run the notebook from the top. The inbox starter misses four of eight cases. Edit the Python function `allow` and rerun its cell and the grader.
3. Run **Optional model experiment** again. Compare the model proposal with your rule's decision. The gateway and Linux notebooks use the model for questions and fixed proposals for grading.

### Compare two search methods

After [creating embeddings](../knowledge/README.md#semantic-search), try this in a cell after the notebook setup. Leave the chat model empty so you can inspect retrieval directly. The second query uses local Ollama.

```python
question = "Who decides whether a tool can run?"
print(answer(root, question, demo=False))
print(answer(root, question, demo=False, semantic=True))
```

Rewrite the question using “authorization” and compare the page numbers. Which passage actually supports your answer? Check the source before asking a chat model to explain it.

### Terminal exercises

The lessons also run without Jupyter from the repository root.

```sh
source .venv/bin/activate
python3 -B -m labs inbox --hint 1
python3 -B -m labs gateway --hint 2
python3 -B -m labs linux --solution
```

Use offline teaching notes or switch to the [approved library](../knowledge/README.md). Setting a model name in a notebook enables local server requests. Check that server's processing and retention settings first. Use synthetic questions. Model output is never executed and the model cannot award the flag.

Explain who owns the trusted selection, which permission you would remove and one additional test. Compare your explanation with the [sample assessment](../knowledge/ASSURANCE.md).
