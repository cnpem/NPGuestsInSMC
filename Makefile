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

# Optional variables for the experiment targets:
#   NTHREADS=<n>  fixed thread count (default: $SLURM_CPUS_PER_TASK, else all CPUs)
#   RESUME=1      skip conditions that already have properties.csv
RUN_ARGS := $(if $(NTHREADS),--nthreads $(NTHREADS)) $(if $(RESUME),--resume)
STRATEGIES := base clash opt optclash

.PHONY: experiments
experiments: ## Run all experiments (base, clash, opt, optclash) on this machine
	@echo "🚀 Running experiments"
	@for s in $(STRATEGIES); do \
		echo "[$$s]"; \
		uv run main.py --config experiments/parameters/$$s/config.json --basedir experiments/parameters/$$s $(RUN_ARGS) || exit 1; \
	done

.PHONY: benchmark
benchmark: ## Time static packing (base): 3 warm-up passes + 5 timed repeats
	@echo "🚀 Running static-packing benchmark"
	@uv run experiments/benchmark.py --warmups 3 --repeats 5 --outdir experiments/benchmark $(if $(NTHREADS),--nthreads $(NTHREADS))

.PHONY: analyze
analyze: ## Build Table 2 data and check results against the committed main branch
	@uv run experiments/analyze.py

.PHONY: clean
clean: ## Remove all untracked files (except .venv, data/ and experiments/logs/)
	@echo "🚀 Removing untracked files"
	@git clean -fdx -e .venv -e data/ -e experiments/logs/ .

help:
	@uv run python -c "import re; \
	[[print(f'\033[36m{m[0]:<20}\033[0m {m[1]}') for m in re.findall(r'^([a-zA-Z0-9_-]+):.*?## (.*)$$', open(makefile).read(), re.M)] for makefile in ('$(MAKEFILE_LIST)').strip().split()]"

.DEFAULT_GOAL := help
