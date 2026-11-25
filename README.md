# reinvent-hackathon-kit

A starter kit for the AWS Road to re:Invent hackathon: a **Strands agent on Amazon Bedrock AgentCore** that can see and act through **any Amazon device**, set up so a team of strangers can build with **Kiro** from minute one.

> Game day: open `.kiro/steering/product.md`, paste the prompt and the judging criteria, and run the `game-day-kickoff` skill.

## What's in the box

| Piece | Where | What it does |
|---|---|---|
| Agent | `app/agent/` | Strands agent on AgentCore Runtime with AgentCore Memory, a Bedrock model and device tools (`device_send`, `recent_device_events`) |
| Live voice | `app/voice/` | Speech-to-speech with Amazon Nova Sonic via Strands `BidiAgent`, sharing the same tools and prompt |
| Device plane | `services/device_api/`, `agentcore/cdk/` | HTTP API + Lambda, IoT Core rule, DynamoDB timeline and command queues, EventBridge bus |
| Device adapters | `devices/` | One contract (`send` / `report`), with HTTP polling, MQTT (IoT Core) adapters, a classic Alexa skill, IoT provisioning and Fire TV notes |
| Dashboard | `web/dashboard/` | Live timeline of everything devices and the agent do, served by CloudFront |
| Kiro setup | `.kiro/` | Steering, skills, hooks, role agents and MCP servers (see below) |
| Submission pack | `docs/`, `PRIOR_WORK.md`, `TEAM.md` | Architecture, demo script, pitch, submission text |

See `docs/architecture.md` for the diagram and why each AWS service is there.

## Quick start

Prereqs: Python 3.12+, Node 20+, [uv](https://docs.astral.sh/uv/), AWS CLI with a profile, AgentCore CLI (`npm i -g @aws/agentcore`), Kiro, and Bedrock model access for the agent model and Nova Sonic in your region.

```bash
cp .env.example .env.local        # set AWS_PROFILE and AWS_REGION
make setup                        # Python deps, CDK deps, pre-commit hooks
make test                         # unit tests, no AWS calls
agentcore deploy                  # deploys agent, memory, device plane and dashboard
agentcore status                  # prints ApiUrl, DashboardUrl, AgentRuntimeArn
make smoke API=<ApiUrl>           # end-to-end check
```

Talk to it:

```bash
HACKKIT_API_URL=<ApiUrl> python -m devices.adapters.http_adapter --device laptop-1      # a fake device
HACKKIT_API_URL=<ApiUrl> python -m devices.adapters.http_adapter --say "say hi on laptop-1"
cd app/voice && uv run voice_agent.py                                                     # live voice
```

Open the `DashboardUrl` to watch it all happen.

## Kiro setup

| Kiro feature | What we ship |
|---|---|
| Steering `.kiro/steering/` | Always: `product.md` (the prompt, criteria, one flow), `tech.md`, `structure.md`. By file: `strands-agent.md`, `cdk.md`. Manual: `#device-alexa`, `#device-firetv`, `#device-iot`, `#device-unknown`. Auto: `pitch.md` |
| Skills `.kiro/skills/` | `game-day-kickoff`, `deploy`, `add-agent-tool`, `add-device-adapter`, `update-architecture`, `submission-pack`, `secrets-check`, `demo-check`, `voice-on-agentcore` |
| Role agents `.kiro/agents/` | `agent-builder`, `device`, `infra`, `story`, each scoped to its folders with deny rules for force-push, stack deletion and reading secrets |
| Hooks `.kiro/hooks/` | Lint on save, tests after each spec task, secrets scan after writes, goal reminder at session start, changelog on agent stop, manual demo smoke test |
| MCP `.kiro/settings/mcp.json` | AWS MCP Server, AgentCore, Strands docs, AWS IaC, draw.io (off) |
| Specs `.kiro/specs/` | The spec this kit was built from, as an example |

Third-party skills are installed per laptop with `make addons` and are never committed. Sources and licenses: `docs/KIRO_ADDONS.md`.

## Game-day roles

| Role | Kiro agent | Owns |
|---|---|---|
| Agent and AWS | `agent-builder` | `app/` |
| Device | `device` | `devices/`, `services/`, `web/` |
| Infra and deploy | `infra` | `agentcore/`, CI |
| Story and pitch | `story` | `docs/`, README, submission |

## Safety

This repo is meant to go public. `make secrets` (gitleaks) runs before commits and in CI. Device certificates live in `devices/iot/certs/` and are gitignored. The agent asks before any action that could hurt someone, cost money or contact a person.

## Pre-existing work

Disclosed in `PRIOR_WORK.md`, as the hackathon rules require.
