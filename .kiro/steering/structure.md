---
inclusion: always
---

# Repo structure

```
app/agent/            Strands agent (AgentCore Runtime code root)
  main.py             entrypoint: BedrockAgentCoreApp + Agent
  prompts.py          persona, mission, rules -> edit MISSION on game day
  tools/              @tool functions (device.py = device_send, recent_device_events)
  tests/              pytest, fakes only
app/voice/            Nova Sonic speech-to-speech agent (same tools and prompt)
agentcore/            AgentCore CLI project: agentcore.json, aws-targets.json
agentcore/cdk/        CDK app; lib/cdk-stack.ts adds the device plane + dashboard
services/device_api/  Lambda behind the HTTP API: /events, /commands, /ask
devices/adapters/     DeviceAdapter contract (base.py) + http and mqtt adapters
devices/alexa/        classic Alexa skill Lambda + interaction model
devices/iot/          provision.sh for IoT Core things and certs
devices/vega/         Fire TV (Vega OS) notes
web/dashboard/        live dashboard (judges' window into the agent)
docs/                 architecture, demo script, pitch, submission
.kiro/                steering, skills, hooks, agents, MCP config, specs
```

## Data contracts

- Command (agent -> device): `{"id","deviceId","action","params","ts"}` on MQTT `hackkit/commands/<deviceId>` and in the `commands#<deviceId>` queue.
- Event (device -> cloud): `POST /events {"deviceId","kind","data","askAgent"?,"prompt"?}` or MQTT `hackkit/events/<deviceId>` with `{"kind","data"}`.
- Timeline item: `{"pk":"timeline","sk":"<ts>#<id>","deviceId","kind","source","data","ts"}`.
