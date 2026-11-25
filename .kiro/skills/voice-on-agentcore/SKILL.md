---
name: voice-on-agentcore
description: Serve the Nova Sonic speech-to-speech agent from AgentCore Runtime over WebSocket instead of the laptop. Use only if live voice must run in the cloud or on a device without a laptop.
---

# Voice on AgentCore (stretch)

Default for the demo: run `app/voice/voice_agent.py` on the laptop next to the device. It's simpler and lower latency.

If voice must run in the cloud:
1. AgentCore Runtime supports bidirectional WebSocket at `/ws` (`@app.websocket` in `bedrock_agentcore.runtime`). Clients connect to `wss://bedrock-agentcore.<region>.amazonaws.com/runtimes/<runtimeArn>/ws` with SigV4 or OAuth.
2. Add a second runtime: `agentcore add runtime` (name `voice`), code root `app/voice`.
3. In its `main.py`, accept the websocket, adapt incoming audio frames to a Strands bidi input stream and agent audio output back to the socket. Use the AWS "bi-directional streaming for AgentCore Runtime" blog sample as the reference; check the current Strands bidi docs with the Strands MCP server first.
4. Test with a small browser client that streams mic audio at 16 kHz PCM.
Budget: 90+ minutes. Only do this if the core flow already works.
