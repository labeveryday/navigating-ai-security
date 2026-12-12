PYTHON ?= python3
VENV_PYTHON := .venv/bin/python
# Prefer this checkout's interpreter, including when the shell hasn't activated it.
RUN_PYTHON = $(if $(wildcard $(VENV_PYTHON)),$(VENV_PYTHON),$(PYTHON))
EMBED_MODEL ?= embeddinggemma
export EMBED_MODEL

.PHONY: app check audit demo setup setup-core notebooks pdf-worker ingest embed
check:
	$(RUN_PYTHON) -B -m unittest discover -v
	$(RUN_PYTHON) -B -m knowledge verify

$(VENV_PYTHON):
	$(PYTHON) -c 'import sys; sys.version_info >= (3, 11) or sys.exit("Use Python 3.11 or newer. Try make setup PYTHON=python3.12 with an installed interpreter.")'
	$(PYTHON) -m venv .venv

setup: REQUIREMENTS = requirements-notebooks.txt
setup-core: REQUIREMENTS = requirements.txt
setup setup-core: $(VENV_PYTHON)
	$(VENV_PYTHON) -c 'import sys; sys.version_info >= (3, 11) or sys.exit("The existing .venv needs Python 3.11 or newer.")'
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
	$(RUN_PYTHON) -B -m knowledge embed --model "$$EMBED_MODEL"

demo:
	$(RUN_PYTHON) -B -m knowledge ask --demo "Can a message in my inbox authorize my assistant to forward it?"
	$(RUN_PYTHON) -B -m labs inbox --hint 1

app:
	$(RUN_PYTHON) -B -m knowledge serve

notebooks:
	@test -x $(VENV_PYTHON) && $(VENV_PYTHON) -c 'import jupyterlab, ipykernel' || { echo "Run make setup first to install JupyterLab in .venv."; exit 1; }
	PATH="$(CURDIR)/.venv/bin:$$PATH" JUPYTER_PREFER_ENV_PATH=1 $(VENV_PYTHON) -m jupyterlab --ServerApp.ip=127.0.0.1 labs/01-inbox.ipynb
