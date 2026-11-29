# reinvent-hackathon-kit

A starter kit for the AWS Road to re:Invent hackathon: a **Strands agent on Amazon Bedrock AgentCore** that can see and act through **any Amazon device**, set up so a team of strangers can build with **Kiro** from minute one.

> Game day (4 hours, live on camera): run `make doctor`, open `.kiro/steering/product.md`, paste the prompt and the judging criteria, and run the `game-day-kickoff` skill. Then follow `docs/run-of-show.md`.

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
| Game-day ops | `docs/run-of-show.md`, `docs/on-camera.md`, `make doctor` | The 4-hour time box, livestream safety, and a laptop preflight |

See `docs/architecture.md` for the diagram and why each AWS service is there.

## Quick start

Build time on the day is **4 hours (12:00 to 4:00 pm PT)**, live on camera, on your own laptop with no external monitor. So everything slow happens the night before, and game day starts at "already deployed". Read `docs/on-camera.md` first.

### Saturday night (each laptop, about 20 minutes, off camera)

Teams are assigned at Saturday's Meet & Greet. Do this the same evening.

Prereqs: Python 3.12+, Node 20+, [uv](https://docs.astral.sh/uv/), AWS CLI v2, `jq`, AgentCore CLI (`npm i -g @aws/agentcore`), Kiro, `gitleaks`. Accounts: AWS (signed in with `aws login`, AWS CLI 2.32.0+, with Bedrock model access; `make doctor` checks your IAM permissions), GitHub, and an **Amazon Developer account** (sign in once at developer.amazon.com and accept the developer agreement).

```bash
git clone <repo> && cd reinvent-hackathon-kit
cp .env.example .env.local        # set AWS_PROFILE and AWS_REGION
make setup                        # Python deps, CDK deps, pre-commit hooks
make doctor                       # all required checks green (masks your account id)
make test                         # unit tests, no AWS calls
```

One person (infra) deploys the team stack the night before, because the first deploy is the slow one:

```bash
make deploy                       # tests, synth, then agentcore deploy
make smoke                        # end-to-end check against the deployed API
git add agentcore/.cli/deployed-state.json && git commit -m "Record team stack" && git push
```

### Game day: building by 12:15

```bash
git pull && make doctor           # 1 min: everyone green
```

Then, in Kiro: open `.kiro/steering/product.md`, paste the prompt and the criteria, and run the `game-day-kickoff` skill. Follow `docs/run-of-show.md` for the rest of the 4 hours.

Talk to it:

```bash
HACKKIT_API_URL=<ApiUrl> python -m devices.adapters.http_adapter --device laptop-1      # a fake device
HACKKIT_API_URL=<ApiUrl> python -m devices.adapters.http_adapter --say "say hi on laptop-1"
cd app/voice && uv run voice_agent.py                                                     # live voice
```

Open the `DashboardUrl` (from `agentcore status`) to watch it all happen. Show the dashboard on stream, not the terminal.

## Kiro setup

| Kiro feature | What we ship |
|---|---|
| Steering `.kiro/steering/` | Always: `product.md` (the prompt, criteria, one flow), `tech.md`, `structure.md`, `team-memory.md` (shared lessons, see below). By file: `strands-agent.md`, `cdk.md`. Always: `#device-firetv` (the confirmed device). Manual: `#device-alexa`, `#device-iot`, `#device-unknown`. Auto: `pitch.md` |
| Skills `.kiro/skills/` | `game-day-kickoff`, `deploy`, `add-agent-tool`, `add-device-adapter`, `update-architecture`, `submission-pack`, `secrets-check`, `demo-check`, `voice-on-agentcore`, `remember` |
| Role agents `.kiro/agents/` | `agent-builder`, `device`, `infra`, `story`, each scoped to its folders with deny rules for force-push, stack deletion and reading secrets |
| Hooks `.kiro/hooks/` | Team sync check at session start, lint on save, tests after each spec task, secrets scan after writes, goal reminder at session start, changelog on agent stop, manual demo smoke test |
| MCP `.kiro/settings/mcp.json` | AWS MCP Server, AgentCore, Strands docs, AWS IaC, draw.io (off) |
| Specs `.kiro/specs/` | The spec this kit was built from, as an example |

**Team memory:** Kiro's own memory is per laptop, so the team shares lessons through git instead. Say "remember ..." and the `remember` skill appends to `.kiro/steering/team-memory.md` and pushes, and every teammate's agent loads it after a pull. How the whole setup works for 5 people: `docs/kiro-team.md`.

Third-party skills are installed per laptop with `make addons` and are never committed. Sources and licenses: `docs/KIRO_ADDONS.md`.

## Claude Code setup

Claude Code works from the same files, so teammates can use either tool. `.kiro/` stays the source of truth; edit there.

| Kiro | Claude Code |
|---|---|
| Always-on steering | `CLAUDE.md` imports `AGENTS.md`, `product.md`, `tech.md`, `structure.md`, `team-memory.md`, `device-firetv.md` |
| File-match steering | `.claude/rules/` loads `strands-agent.md` and `cdk.md` for their paths |
| Skills | `.claude/skills/` links to `.kiro/skills/`: `/game-day-kickoff`, `/remember`, `/deploy`, ... |
| Hooks | `.claude/settings.json`: sync check at session start, lint and secrets scan after every edit |
| Role agents' deny rules | `permissions.deny` in `.claude/settings.json` (force-push, stack deletion, `.env*`, certs, `printenv`) |
| Role agents | `.claude/agents/`: `agent-builder`, `device`, `infra`, `story` subagents |
| MCP servers | `.mcp.json` (needs `uv`; export `AWS_PROFILE` and `AWS_REGION` in your shell, since Claude Code doesn't read `.env.local`) |

Personal Claude Code settings go in `.claude/settings.local.json` (gitignored).

## Game-day roles

| Role | Kiro agent | Owns |
|---|---|---|
| Agent and AWS | `agent-builder` | `app/` |
| Device | `device` | `devices/`, `services/`, `web/` |
| Infra and deploy | `infra` | `agentcore/`, CI |
| Story and pitch | `story` | `docs/`, README, submission |

## Safety

Screens are livestreamed all day, so follow `docs/on-camera.md`. This repo is meant to go public. `make secrets` (gitleaks) runs before commits and in CI. Device certificates live in `devices/iot/certs/` and are gitignored. The agent asks before any action that could hurt someone, cost money or contact a person.

## Pre-existing work

Disclosed in `PRIOR_WORK.md`, as the hackathon rules require.
