---
inclusion: always
---

# Tech stack and rules

## Stack (do not swap pieces on game day)

- Agent: Strands Agents (Python) on Amazon Bedrock AgentCore Runtime, scaffolded by the AgentCore CLI (`@aws/agentcore`). Code in `app/agent/`.
- Model: Bedrock, id in `app/agent/model/load.py` (override with `MODEL_ID`). Voice: Amazon Nova Sonic via Strands `BidiAgent` in `app/voice/`.
- Memory: AgentCore Memory (semantic + episodic), wired in `app/agent/memory/session.py`.
- Infra: AWS CDK (TypeScript) in `agentcore/cdk/`, deployed with `agentcore deploy`. One stack, one region.
- Device plane: DynamoDB events table, EventBridge bus, HTTP API + Lambda (`services/device_api/`), IoT Core rule.
- Dashboard: static HTML in `web/dashboard/`, served by CloudFront.

## Rules

- The agent reaches devices only through the `device_send` tool. Devices reach the agent only through the device API or MQTT. Never couple agent code to one device.
- New agent capability = a new `@tool` in `app/agent/tools/` with a docstring the model can read, plus a unit test with fakes (no live AWS calls in tests).
- Python: type hints, small functions, `ruff` clean. TypeScript: strict mode.
- Least privilege: grant with the construct helpers (`agent.grantReadWrite(table)`, `bus.grantPutEventsTo(fn)`), never `*` actions.
- NO SECRETS IN THE REPO. This repo goes public. Use environment variables, `.env.local` (gitignored), or Secrets Manager. Never paste keys into code, docs, tests or chat transcripts.
- SCREENS ARE LIVESTREAMED. Never print environment variables, credentials, `.env*` files, certificates or the full AWS account id in a terminal or chat. Don't propose commands like `env`, `printenv`, `cat .env.local` or raw `aws sts get-caller-identity`. Use `make doctor` instead. See `docs/on-camera.md`.
- Never run `cdk destroy`, delete stacks, or force-push without a human saying so.
- AWS access from Kiro goes through MCP servers (Kiro CLI V3 has no built-in AWS tool).
- Prefer the boring, working option. A demo that works beats a clever one that might.
