---
name: demo-check
description: Rehearse-proof the live demo - smoke test the deployed stack, warm the agent, and walk the demo script. Use before rehearsals, before pitching, or when asked if the demo works.
---

# Demo check

1. `make smoke API=<ApiUrl>`: posts an event, asks the agent, checks the timeline. All must pass.
2. Warm the agent: send the first demo line once so the runtime and model are warm.
3. Walk `docs/demo-script.md` step by step against the real device. Note anything slower than 3 seconds.
4. Check the fallbacks: backup video file present and plays offline; dashboard loads on the phone hotspot.
5. Report a go/no-go list. Don't change code during this skill; file fixes as tasks.
