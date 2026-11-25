---
inclusion: manual
---

# Device: Fire TV (Vega OS) or Fire tablet

- Check the model first: Vega OS (React Native, Vega SDK, macOS/Linux only) vs Fire OS (Android).
- Vega: start from the Hello World template; poll `GET /commands?deviceId=firetv-1` every second and render `say`/`show` full screen; send remote presses to `POST /events` with `askAgent: true`. See `devices/vega/README.md`.
- Install Amazon Devices Builder Tools for Kiro (see `docs/KIRO_ADDONS.md`) for Vega docs and APIs. Do not commit its files (proprietary).
- TV UI: big text, D-pad focus states, nothing smaller than 24 px.
- Fallback that always works: open the dashboard URL in the device browser.
