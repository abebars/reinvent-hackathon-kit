# Changelog

One line per meaningful change on game day (the AgentStop hook appends here).

- 13:17 infra: stack code now matches the live stack (named dashboard access control, MODEL_ID pinned), so deploys from main stop rolling back
- 13:46 infra: Bee API for the ghost scenes: "ghost" wake word, 45 s reply window, one demo session, async agent call (no 30 s cut-off), Polly + audio bucket for voices
- 14:05 infra: fallback-page and curl lines from bee-1 now share the demo session with Bee lines, so the ghosts keep the conversation
- 14:29 device: Bee runbook: make bee-stream (reconnects on drops) and make bee-latency (times door, Bee and agent); docs say the wake word is now "ghost"
- 14:35 device: bee-stream now pipes bee stream --json through bee_forward.py (the Bee CLI wants a body template for webhooks)
- 14:43 device: noisy-room filters for the Bee forwarder (BEE_KEYWORDS=demo, BEE_SPEAKER)
