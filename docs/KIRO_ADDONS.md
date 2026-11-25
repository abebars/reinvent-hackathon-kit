# Third-party Kiro add-ons

Vetted on 2026-11-25. Everything here is installed on each laptop, **not committed**, so the public repo only holds our own work. List what you actually used in `PRIOR_WORK.md`.

## Install

```bash
make addons                      # vendor skills into .kiro/skills/vendor/ (gitignored)
WITH_FIRETV=1 make addons        # also the Fire TV UI skill
```

MCP servers are already configured in `.kiro/settings/mcp.json` (needs `uv` and an AWS profile). Powers install from Kiro's Powers panel.

## Ranked picks

| # | Add-on | Type | License | What it gives us | Watch out for |
|---|---|---|---|---|---|
| 1 | [AWS Agent Toolkit](https://github.com/aws/agent-toolkit-for-aws) `aws-agents` skills (get-started, build, connect, deploy, debug, optimize) | Skills | Apache-2.0 | AWS's own playbook for AgentCore Runtime, Gateway, Policy, Memory, evals | Needs AgentCore CLI, Node 20+, Python 3.11+ with uv |
| 2 | [AWS MCP Server](https://github.com/aws/agent-toolkit-for-aws) (`mcp-proxy-for-aws`) | MCP (`aws`) | Apache-2.0 | AWS docs search, skills, and `call_aws` for any AWS API (Kiro CLI V3 has no built-in AWS tool) | `call_aws` writes to the account with your credentials; keep it on ask |
| 3 | Agent Toolkit `aws-core` skills: `cdk`, `bedrock` | Skills | Apache-2.0 | CDK and Bedrock best practice, which feeds the code-craftsmanship score | Copy only what we use to keep context small |
| 4 | [Bedrock AgentCore MCP Server](https://github.com/awslabs/mcp/tree/main/src/amazon-bedrock-agentcore-mcp-server) | MCP (`agentcore`) | Apache-2.0 | Live control and docs for Runtime, Memory, Gateway, Policy, Web Search | 100+ tools; we limit them with `AGENTCORE_ENABLE_TOOLS` |
| 5 | Kiro Power **aws-agentcore** | Power | Kiro registry | Guided `agentcore create/dev/deploy` loop | Its auto-approve list may be stale; review before approving |
| 6 | [Strands skill](https://github.com/strands-agents/harness-sdk) + `strands-agents-mcp-server` | Skill + MCP (`strands`) | Apache-2.0 | Current Strands APIs (they move fast), stops made-up APIs | The old `strands-agents/mcp-server` repo is archived |
| 7 | [AWS IaC MCP Server](https://github.com/awslabs/mcp/tree/main/src/aws-iac-mcp-server) | MCP (`aws-iac`) | Apache-2.0 | CDK samples, cfn-lint/guard validation, deploy troubleshooting | Reads CloudTrail when troubleshooting |
| 8 | [Anthropic skills](https://github.com/anthropics/skills): `frontend-design`, `webapp-testing`, `pptx`, `skill-creator` | Skills | Apache-2.0 (per folder) | Better-looking dashboard, Playwright screenshots, the pitch deck, a custom skill for the surprise prompt in minutes | `webapp-testing`/`pptx` need Playwright / python-pptx installed beforehand |
| 9 | [Draw.io MCP](https://github.com/aws-samples/sample-drawio-mcp) | MCP (`drawio`, off by default) | MIT-0 | Architecture slide with official AWS icons, offline | Pre-release; turn on only if needed |

## Only if the device matches

| Device | Add-on | License | Rule |
|---|---|---|---|
| Fire TV / Vega | [Amazon Devices Builder Tools](https://developer.amazon.com/docs/adbt/get-started.html): `npx -y @amazon-devices/amazon-devices-buildertools-mcp@latest init-context --agent kiro --force` | Proprietary (UNLICENSED) | Use, **never commit**. Sends anonymous telemetry by default. Needs Node 18-24 |
| Fire TV / Vega | [devices-agent-skills](https://github.com/AmazonAppDev/devices-agent-skills) `rn-tv-ui-best-practices` | MIT | Fine to use; installed by `WITH_FIRETV=1 make addons` |
| Echo / Alexa+ | Alexa+ add-on agent skills + `@alexa-ai/cli` | Alexa+ Add-On Program Materials License | Use, **never commit** (gitignored). Alexa+ paths are Preview and need allowlisting, so the classic skill in `devices/alexa/` is our default |

## Skipped

- AWS Diagram MCP Server: removed from awslabs/mcp. Use draw.io MCP.
- Cloud Control API, IAM, Kendra, Q Business MCP servers: deprecated upstream.
- Running AWS Documentation MCP or AWS Knowledge MCP as well as the AWS MCP Server: same docs search, more context.
- Agent Toolkit "plugins": built for other tools; for Kiro use the skills plus the MCP server.
