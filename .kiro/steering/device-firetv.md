---
inclusion: always
---

# Device: Fire TV on Vega OS (confirmed for this hackathon)

- The device is a Fire TV on **Vega OS**: React Native 0.83 apps, Vega SDK 2.0, built on macOS or Linux only.
- The app already exists: `devices/vega/app/`. Read `devices/vega/README.md` before changing it. Do not start a new Vega project.
- The agent drives the TV only through `device_send("firetv-1", action, params)`. Actions: `say {text}`, `show {title, text, emoji, imageUrl, items}`, `theme {background, accent}`, `clear`. To add a verb, change `applyCommand()` in `devices/vega/app/src/hackkit.ts`, add a test in `src/__tests__/hackkit.test.ts`, and mirror it in `web/dashboard/tv.html`.
- Remote presses arrive as events `remote.press {key}`. Select and play/pause ask the agent; the prompt is in `App.tsx` `onKey()`.
- Keep logic in `hackkit.ts` (pure, tested with `make vega-test`), and keep `App.tsx` to layout and hooks.
- TV UI: 10-foot design, nothing under 24 px, 5% safe margin, high contrast. D-pad focus states if you add buttons.
- Use the Amazon Devices Builder Tools MCP for Vega APIs (installed per laptop, never committed).
- Fallback that always works: `<dashboard URL>/tv.html` in the Fire TV browser.
