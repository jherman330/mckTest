.PHONY: test test-lib test-plugins lint lint-ruff lint-pyright lint-bandit lint-audit lint-shellcheck lint-actions lint-fix fmt check-hooks check-blocked-sync pre-commit-install pre-commit-run help

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

test: test-lib test-plugins ## Run all tests

test-lib: ## Run shared library tests
	@echo "=== Testing lib/ ==="
	@python3 -m pytest lib/tests/ -v --tb=short

test-plugins: ## Run all plugin tests
	@failed=0; total=0; \
	for plugin in plugins/*/; do \
		if [ -d "$$plugin/lib/tests" ]; then \
			total=$$((total + 1)); \
			echo ""; \
			echo "=== Testing $$(basename $$plugin) ==="; \
			python3 -m pytest "$$plugin/lib/tests" -v --tb=short || failed=$$((failed + 1)); \
		fi; \
	done; \
	echo ""; \
	echo "=== Plugin Test Summary: $$((total - failed))/$$total passed ==="; \
	[ $$failed -eq 0 ]

test-plugin: ## Run tests for a specific plugin (usage: make test-plugin PLUGIN=pdlc-quality-gates)
	@if [ -z "$(PLUGIN)" ]; then \
		echo "Error: specify PLUGIN=<name>"; \
		echo "Available plugins with tests:"; \
		for p in plugins/*/lib/tests/; do echo "  $$(basename $$(dirname $$(dirname $$p)))"; done; \
		exit 1; \
	fi
	@echo "=== Testing $(PLUGIN) ==="
	@python3 -m pytest "plugins/$(PLUGIN)/lib/tests" -v --tb=short

RUFF := $(shell command -v ruff 2>/dev/null || echo uvx ruff)
PYRIGHT := $(shell command -v pyright 2>/dev/null || echo uvx pyright)
RUFF_ARGS ?=
PYRIGHT_ARGS ?=

SHELLCHECK := $(shell command -v shellcheck 2>/dev/null)
ACTIONLINT := $(shell command -v actionlint 2>/dev/null)

BANDIT := $(shell command -v bandit 2>/dev/null || echo uvx bandit)

PIP_AUDIT := $(shell command -v pip-audit 2>/dev/null || echo uvx pip-audit)

lint: lint-ruff lint-pyright lint-bandit lint-audit lint-shellcheck lint-actions ## Run all linting

lint-ruff: ## Run ruff linter (RUFF_ARGS="--select F" to filter)
	@echo "=== Ruff ==="
	@$(RUFF) check lib/ plugins/ $(RUFF_ARGS)

lint-pyright: ## Run pyright type checker (PYRIGHT_ARGS="--warnings" for extra checks)
	@echo "=== Pyright ==="
	@$(PYRIGHT) lib/ plugins/ $(PYRIGHT_ARGS)

lint-bandit: ## Run bandit security linter on Python files
	@echo "=== Bandit ==="
	@$(BANDIT) -r lib/ plugins/ \
		--exclude='**/node_modules/**,**/.venv/**,**/__pycache__/**,**/tests/**' \
		--skip B310,B314,B104 \
		-q -ll

lint-audit: ## Audit dependencies for known vulnerabilities
	@echo "=== pip-audit ==="
	@failed=0; \
	for proj in $$(find plugins -name pyproject.toml -not -path '*/node_modules/*' -not -path '*/.venv/*'); do \
		dir=$$(dirname "$$proj"); \
		echo "  Auditing $$dir..."; \
		(cd "$$dir" && $(PIP_AUDIT) --desc --skip-editable) || failed=$$((failed + 1)); \
	done; \
	[ $$failed -eq 0 ]

lint-shellcheck: ## Run shellcheck on shell scripts
ifdef SHELLCHECK
	@echo "=== ShellCheck ==="
	@$(SHELLCHECK) -x -s bash \
		plugins-install.sh template-install.sh setup.sh plugins-status.sh plugin-scaffold.sh \
		lib/common.sh \
		$$(find plugins -name '*.sh' -not -path '*/node_modules/*' -not -path '*/.venv/*' 2>/dev/null)
else
	@echo "=== ShellCheck (skipped — not installed) ==="
	@echo "  Install: brew install shellcheck"
endif

lint-actions: ## Run actionlint on GitHub Actions workflows
ifdef ACTIONLINT
	@echo "=== actionlint ==="
	@if [ -d templates/project-boilerplate/github/workflows ]; then \
		$(ACTIONLINT) templates/project-boilerplate/github/workflows/*.yml; \
	fi
else
	@echo "=== actionlint (skipped — not installed) ==="
	@echo "  Install: brew install actionlint"
endif

lint-fix: ## Auto-fix ruff issues (RUFF_ARGS="--unsafe-fixes" for all fixes)
	@$(RUFF) check --fix lib/ plugins/ $(RUFF_ARGS)

fmt: ## Auto-format Python files (ruff format)
	@echo "=== Formatting ==="
	@$(RUFF) format lib/ plugins/

check-hooks: ## Check hook script consistency across harnesses
	@echo "=== Hook Consistency Check ==="
	@python3 lib/check_hooks.py

check-blocked-sync: ## Verify blocked-command lists are in sync (hook_helpers.py vs Cursor variant)
	@echo "=== Blocked-List Sync Check ==="
	@python3 lib/check_blocked_sync.py

status: ## Show plugin install status
	@./plugins-status.sh

pre-commit-install: ## Install pre-commit git hooks
	@pre-commit install
	@echo "pre-commit hooks installed"

pre-commit-run: ## Run pre-commit on all files
	@pre-commit run --all-files

verify: test lint ## Run tests and linting (CI gate)
	@echo ""
	@echo "=== All checks passed ==="
