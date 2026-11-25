---
name: update-architecture
description: Refresh the architecture diagram and the list of AWS services and why each is used. Use after adding a service, before the freeze, or when asked for an architecture diagram or slide.
---

# Update the architecture

1. Read `agentcore/agentcore.json`, `agentcore/cdk/lib/cdk-stack.ts`, `app/agent/tools/` and the device adapters actually in use.
2. Rewrite the Mermaid diagram in `docs/architecture.md`: device -> API/MQTT -> agent on AgentCore Runtime -> tools -> devices + dashboard. Only include what exists in code.
3. Rewrite the "AWS services and why" table in `docs/architecture.md` and the README: one row per service, one job each, in the judges' words where possible.
4. If the drawio MCP server is installed, also generate `docs/architecture.drawio` with AWS icons for the slide.
5. Never list a service we don't use.
