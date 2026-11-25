# Pre-existing and third-party work

The hackathon rules allow pre-existing work if it is disclosed and significantly changed. Everything that existed before game day is listed here. Game day starts at git tag `kit-v1`; compare with `git diff --stat kit-v1..HEAD`.

| Work | Source | License | How we changed it on game day |
|---|---|---|---|
| This starter kit (agent skeleton, device plane, adapters, dashboard, `.kiro/` setup) | Built by our team before the event, tag `kit-v1` | Ours | TBD at the freeze |
| AgentCore project scaffold (`app/agent/main.py`, `parse.py`, `memory/`, `agentcore/cdk/bin`) | `agentcore create --template agent-python-strands` from the AgentCore CLI (`@aws/agentcore`) | Apache-2.0 | Replaced tools, prompt and model config; extended the CDK stack |
| Strands Agents, Bedrock AgentCore SDK, AgentCore CDK constructs, AWS CDK | PyPI / npm | Apache-2.0 | Used as libraries |
| Third-party Kiro skills, powers and MCP servers | See `docs/KIRO_ADDONS.md` | See that file | Used as development tools, not shipped in the repo |
