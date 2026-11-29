.PHONY: doctor setup test lint secrets smoke dev deploy synth addons vega-config vega-test bee-stream bee-latency bee-say

PY ?= python3
# Region: .env.local, then your shell, then the kit default us-east-1. Exported so agentcore/aws use it.
-include .env.local
ifeq ($(strip $(AWS_REGION)),)
AWS_REGION := us-east-1
endif
export AWS_REGION
# The deployed API URL, read from the stack's outputs (deployed-state.json holds no outputs, and it has the
# account id, so it stays uncommitted). Evaluated only by targets that use it: make smoke, make vega-config.
STACK ?= AgentCore-hackkit-default
API ?= $(shell aws cloudformation describe-stacks --region $(AWS_REGION) --stack-name $(STACK) --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" --output text 2>/dev/null)

doctor: ## laptop preflight, safe on camera (masks account id)
	./scripts/doctor.sh

setup: ## install everything for local work
	$(PY) -m pip install -q -e "app/agent" pytest ruff paho-mqtt
	cd agentcore/cdk && npm install --silent
	pre-commit install || echo "pre-commit not installed: pip install pre-commit"

test: ## all unit tests (no AWS calls)
	cd app/agent && $(PY) -m pytest -q tests
	$(PY) -m pytest -q services/device_api/tests devices/tests
	node --test devices/vega/app/src/__tests__/*.test.ts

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

bee-stream: ## stream the Bee into POST /events and reconnect on drops: make bee-stream [API=https://...] [QUIET=1]
	@test -n "$(API)" || { echo "no API URL: deploy first or pass API=https://..."; exit 1; }
	API_URL="$(API)" ./scripts/bee-stream.sh

bee-say: ## typed Bee fallback, same path as a spoken line: make bee-say LINE="Ghosts, are you there?"
	@test -n "$(API)" || { echo "no API URL: deploy first or pass API=https://..."; exit 1; }
	API_URL="$(API)" ./scripts/bee-say.sh "$(LINE)"

bee-latency: ## time the Bee path: make bee-latency [MODE=api|bee] [ARGS=--no-wake]
	@test -n "$(API)" || { echo "no API URL: deploy first or pass API=https://..."; exit 1; }
	$(PY) scripts/bee_latency.py $(or $(MODE),api) --api "$(API)" $(ARGS)

addons: ## install third-party Kiro skills (not committed, see docs/KIRO_ADDONS.md)
	./scripts/install_kiro_addons.sh

vega-test: ## Fire TV app logic tests (plain Node, no Vega SDK needed)
	node --test devices/vega/app/src/__tests__/*.test.ts

vega-config: ## write the deployed API URL into the Fire TV app: make vega-config [API=https://...]
	@test -n "$(API)" || { echo "no API URL: deploy first or pass API=https://..."; exit 1; }
	@case "$(API)" in https://*) ;; *) echo "API must be https://"; exit 1;; esac
	sed -i.bak -E "s#^export const HACKKIT_API_URL = .*#export const HACKKIT_API_URL = '$(API)';#" devices/vega/app/src/config.ts && rm -f devices/vega/app/src/config.ts.bak
	@echo "Fire TV app now points at $(API)"
