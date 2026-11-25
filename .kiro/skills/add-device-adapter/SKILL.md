---
name: add-device-adapter
description: Connect a new physical device to the agent through the adapter layer. Use when the game-day device is known, or when adding a device, hardware, Echo, Fire TV, board, camera or sensor.
---

# Add a device adapter

1. Read `devices/adapters/base.py` (the contract) and the matching steering file: `#device-alexa`, `#device-firetv`, `#device-iot` or `#device-unknown`.
2. Pick the pipe: MQTT (`mqtt_adapter.py`) for IoT hardware, the Alexa skill for Echo, HTTP polling (`http_adapter.py`) for anything else that can make HTTPS calls.
3. Copy the closest adapter to `devices/adapters/<device>_adapter.py`. Implement `send(command)` for each action the demo needs (`say`, `show`, `led`, ...). Call `self.report(kind, data, ask_agent=True)` when the device senses something the agent should react to.
4. Add the device id and its actions to `.kiro/steering/product.md` and the RULES in `app/agent/prompts.py` so the agent uses the right `device_id` and verbs.
5. Add a test in `devices/tests/` with a recording adapter (see `test_adapters.py`).
6. Prove the loop both ways and show it on the dashboard. Then record backup video #1.
