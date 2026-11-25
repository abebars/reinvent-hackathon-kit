---
inclusion: manual
---

# Device: AWS IoT dev hardware (ESP32, Raspberry Pi, Greengrass, sensors)

- Provision: `./devices/iot/provision.sh <device-id>` creates the thing, cert and a least-privilege policy, and prints the run command.
- Linux boards: `python -m devices.adapters.mqtt_adapter --device <id> --endpoint <ats-endpoint> --certs devices/iot/certs/<id>`; replace `send()` with GPIO/display code.
- Microcontrollers: publish JSON `{"kind","data"}` to `hackkit/events/<id>`, subscribe to `hackkit/commands/<id>`.
- Venue Wi-Fi blocks 8883? Use port 443 with ALPN `x-amzn-mqtt-ca` (`--port 443`).
- Certs are in `devices/iot/certs/` and gitignored. Never commit them.
