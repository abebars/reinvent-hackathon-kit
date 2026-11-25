---
inclusion: manual
---

# Device: unknown. First-hour playbook

Goal by 60 minutes: the device does something because our agent said so, or the agent reacts to the device.

1. Identify it (0-10 min): model, OS, inputs (mic, camera, buttons, sensors), outputs (screen, speaker, lights, motor). Ask staff for their getting-started link and credentials.
2. Pick the thinnest pipe (10-20 min): official SDK to AWS > MQTT to IoT Core > HTTPS to our API > dashboard in its browser > its own cloud via webhook.
3. Hello world both ways (20-45 min): one event lands on the dashboard; one agent command does something visible.
4. Wrap it (45-60 min): copy `devices/adapters/http_adapter.py`, implement `send()`, commit. Run the `add-device-adapter` skill.
5. Not working at 60 minutes? Fall back to the boring pipe and keep going.
