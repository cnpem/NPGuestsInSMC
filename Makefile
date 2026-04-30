.PHONY: install
install: ## Install the virtual environment and install the pre-commit hooks
	@echo "🚀 Creating virtual environment using uv"
	@uv sync
	@uv pip install .[dev]
	@echo "🔧 Installing pre-commit hooks"
	@uv run pre-commit install

.PHONY: check
check: ## Run code quality tools.
	@echo "🚀 Checking lock file consistency with 'pyproject.toml'"
	@uv lock --locked
	@echo "🚀 Linting code: Running pre-commit"
	@uv run pre-commit run -a
	@echo "🚀 Static type checking: Running mypy"
	@uv run mypy

.PHONY: predictions
predictions: ## Run predictions
	@echo "🚀 Running predictions"
	@uv run main.py --config config.json --basedir predictions/

.PHONY: experiments
experiments: ## Run experiments
	@echo "🚀 Running experiments"
	@echo "[1] Base parameters"
	@uv run main.py --config experiments/parameters/base/config.json --basedir experiments/parameters/base
	@echo "[2] Clashing tolerance"
	@uv run main.py --config experiments/parameters/clash/config.json --basedir experiments/parameters/clash
	@echo "[3] Optimization"
	@uv run main.py --config experiments/parameters/opt/config.json --basedir experiments/parameters/opt
	@echo "[4] Optimization with clashing tolerance"
	@uv run main.py --config experiments/parameters/optclash/config.json --basedir experiments/parameters/optclash

.PHONY: clean
clean: ## Remove all untracked files (except .venv and data/)
	@echo "🚀 Removing untracked files"
	@git clean -fdx -e .venv -e data/ -e results/ -e etc/ .

help:
	@uv run python -c "import re; \
	[[print(f'\033[36m{m[0]:<20}\033[0m {m[1]}') for m in re.findall(r'^([a-zA-Z0-9_-]+):.*?## (.*)$$', open(makefile).read(), re.M)] for makefile in ('$(MAKEFILE_LIST)').strip().split()]"

.DEFAULT_GOAL := help
