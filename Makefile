.PHONY: doctor setup test lint secrets smoke dev deploy synth addons

PY ?= python3
API ?= $(shell jq -r '.. | .ApiUrl? // empty' agentcore/.cli/deployed-state.json 2>/dev/null | head -1)

doctor: ## laptop preflight, safe on camera (masks account id)
	./scripts/doctor.sh

setup: ## install everything for local work
	$(PY) -m pip install -q -e "app/agent" pytest ruff paho-mqtt
	cd agentcore/cdk && npm install --silent
	pre-commit install || echo "pre-commit not installed: pip install pre-commit"

test: ## all unit tests (no AWS calls)
	cd app/agent && $(PY) -m pytest -q tests
	$(PY) -m pytest -q services/device_api/tests devices/tests

lint:
	ruff check . && ruff format --check .
	cd agentcore/cdk && npx tsc --noEmit

secrets: ## scan working tree and history for secrets
	./scripts/secrets_scan.sh --all

synth: ## type-check the CDK app
	cd agentcore/cdk && npm run build

dev: ## run the agent locally
	agentcore dev

deploy: test synth
	agentcore deploy

smoke: ## end-to-end check against the deployed API: make smoke API=https://...
	./scripts/smoke_test.sh "$(API)"

addons: ## install third-party Kiro skills (not committed, see docs/KIRO_ADDONS.md)
	./scripts/install_kiro_addons.sh
