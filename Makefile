PYTHON ?= python3
VENV_PYTHON := .venv/bin/python
# Prefer this checkout's interpreter, including when the shell hasn't activated it.
RUN_PYTHON = $(if $(wildcard $(VENV_PYTHON)),$(VENV_PYTHON),$(PYTHON))
export EMBED_MODEL
JUPYTER_ENV = PATH="$(CURDIR)/.venv/bin:$$PATH" JUPYTER_PREFER_ENV_PATH=1 PYTHONDONTWRITEBYTECODE=1

.PHONY: app check check-notebooks audit demo setup setup-core notebooks pdf-worker ingest embed rebuild
check:
	@if test -x $(VENV_PYTHON); then $(VENV_PYTHON) -m pip check; fi
	@if command -v node >/dev/null 2>&1; then \
		for script in knowledge/static/*.js; do node --input-type=module --check < "$$script" || exit 1; done; \
	else echo "Node unavailable. Skipping the optional JavaScript syntax check."; fi
	$(RUN_PYTHON) -B -m unittest discover -v
	$(RUN_PYTHON) -B -m knowledge verify

$(VENV_PYTHON):
	$(PYTHON) -c 'import sys; sys.version_info >= (3, 11) or sys.exit("Use Python 3.11 or newer. Try make setup PYTHON=python3.12 with an installed interpreter.")'
	$(PYTHON) -m venv .venv

setup: REQUIREMENTS = requirements-notebooks.txt
setup-core: REQUIREMENTS = requirements.txt
setup setup-core: $(VENV_PYTHON)
	$(VENV_PYTHON) -c 'import sys; sys.version_info >= (3, 11) or sys.exit("The existing .venv needs Python 3.11 or newer.")'
	$(VENV_PYTHON) -m pip --require-virtualenv install --only-binary=:all: pip==26.3.1
	$(VENV_PYTHON) -m pip --require-virtualenv install -r $(REQUIREMENTS)
	$(VENV_PYTHON) -m pip check
	$(VENV_PYTHON) -B -c 'from knowledge.assistant import demo_search; demo_search("inbox")'
	@echo "Fieldbook is ready. Run make app$(if $(filter setup,$@), or make notebooks)."

audit:
	$(RUN_PYTHON) -B -m knowledge audit

pdf-worker:
	$(RUN_PYTHON) -B -m knowledge pin-worker

ingest: audit
	$(RUN_PYTHON) -B -m knowledge stage --docker --all
	@echo "Review documents in Library, then run make embed."

embed:
	$(RUN_PYTHON) -B -m knowledge embed

rebuild:
	$(RUN_PYTHON) -B -m knowledge build --fresh
	@echo "Keyword index recreated. Run make embed to restore semantic search."

demo:
	$(RUN_PYTHON) -B -m knowledge ask --demo "Can a message in my inbox authorize my assistant to forward it?"
	$(RUN_PYTHON) -B -m labs inbox --hint 1

app:
	$(RUN_PYTHON) -B -m knowledge serve

notebooks check-notebooks: check-jupyter

.PHONY: check-jupyter
check-jupyter:
	@test -x $(VENV_PYTHON) && $(VENV_PYTHON) -c 'import jupyterlab, ipykernel' || { echo "Run make setup first to install JupyterLab in .venv."; exit 1; }

notebooks:
	$(JUPYTER_ENV) $(VENV_PYTHON) -m jupyterlab \
		--ServerApp.ip=127.0.0.1 --MappingKernelManager.transport_encryption=auto labs/00-start.ipynb

# Opt-in only. Running a notebook executes the learner's local edits.
check-notebooks:
	$(JUPYTER_ENV) $(VENV_PYTHON) -m nbconvert --execute --to notebook --stdout \
		--KernelManager.transport_encryption=auto --ExecutePreprocessor.timeout=480 \
		labs/00-start.ipynb labs/01-direct.ipynb labs/02-inbox.ipynb labs/03-rag.ipynb \
		labs/04-gateway.ipynb labs/05-memory.ipynb labs/06-linux.ipynb \
		labs/07-llm.ipynb labs/08-agent.ipynb labs/09-data.ipynb labs/10-mcp.ipynb \
		labs/11-runtime.ipynb labs/12-team.ipynb labs/13-govern.ipynb \
		labs/14-controls.ipynb labs/15-evaluation.ipynb labs/16-assurance.ipynb > /dev/null
