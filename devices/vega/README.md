# Fire TV (Vega OS): the confirmed device

The device for Road to re:Invent 2026 is **Fire TV on Vega OS**. Vega apps are React Native 0.83 apps built with the Vega SDK 2.0. The SDK runs on **macOS or Linux only** (no Windows, no WSL).

```
Fire TV (Vega app)  --GET /commands every 1 s-->  device API  <--device_send--  Strands agent (AgentCore)
                    --POST /events {askAgent}-->             --> agent reply
```

What is already built:

| Path | What it is |
|---|---|
| `app/` | A working Vega app, "Hack Kit TV". It polls `/commands`, renders `say`, `show`, `theme`, `clear` full screen, and sends remote presses to `/events` (select and play/pause ask the agent). |
| `app/src/hackkit.ts` | All the logic (command folding, API client, key filter). Plain TypeScript, tested with `make vega-test`. |
| `app/src/App.tsx` | The screen. Game day changes live here: look, layout, the prompt sent on select. |
| `app/src/config.ts` | API URL and device id. `make vega-config` fills in the URL. |
| `web/dashboard/tv.html` | Browser twin of the app. Same commands, same look. Deployed with the dashboard at `<dashboard URL>/tv.html`. |

Commands the agent can send with `device_send("firetv-1", action, params)`:

| action | params |
|---|---|
| `say` | `text` |
| `show` | `title`, `text`, `emoji`, `imageUrl`, `items` (up to 8 lines) |
| `theme` | `background`, `accent` (hex or color name) |
| `clear` | none |

Anything else still appears on screen as text, so a new verb is never silently lost. Add real handling in `applyCommand()` and mirror it in `tv.html`.

## Tonight (Saturday), per device laptop (Mac or Linux)

Do this off camera. It takes 30 to 60 minutes the first time. Do it on at least two laptops.

1. **Node 22+** (`node -v`).
2. **Install the Vega SDK** from developer.amazon.com (Fire TV, Vega, Get started). Sign in with your Amazon Developer account. Check: `vega --version`.
3. **Start the virtual device:** `vega virtual-device start`. Check: `vega device list` shows `VirtualDevice`. If `vega` is not found after install, run `source ~/vega/env`, then `vega update`.
4. **Build and run the kit app:**
   ```bash
   make vega-config                      # writes the deployed API URL into the app
   cd devices/vega/app && npm install
   npm run build:debug
   npm run vvd:mac                       # Apple silicon. Intel Mac or Linux: npm run vvd:intel
   ```
   In another terminal: `make smoke`. The smoke device is different, so instead ask the dashboard: "show hello on firetv-1". It should appear on the virtual device within a second or two.
5. **Kiro help for Vega:** `npx -y @amazon-devices/amazon-devices-buildertools-mcp@latest init-context --agent kiro --force` (proprietary license and anonymous telemetry, so use it but don't commit its files. See `docs/KIRO_ADDONS.md`).
6. **Pack a travel router or phone hotspot** (plain WPA2, no sign-in page). Write the SSID and password on a card, not on screen.
7. Note the build time and anything that broke in `.kiro/steering/team-memory.md`.

Windows laptops: skip the SDK. Those teammates own the agent, infra and story, and preview the TV screen with `tv.html?api=<ApiUrl>` (Enter is select, arrows are the d-pad).

## Game day, first 15 minutes with the real stick

1. Check the model: Settings, My Fire TV, About. It must say Vega OS. If it says Fire OS, it is an Android stick: use the browser fallback below and ask the Developer Advocate.
2. Join the stick to the team router, the same network as the device laptop.
3. Turn on Developer Mode (Amazon's Vega 2.0 docs):
   - Settings, My Fire TV, About, select the device name, then press the center button 7 times until "You have now enabled Developer options" appears.
   - Back to My Fire TV, Developer options, Developer Mode, Continue. The TV shows a 6-character code that expires in 5 minutes.
   - On the laptop: `vega devmode login` (opens a browser, click Allow with your Amazon Developer account), then `vega devmode enable-device --code <CODE>`. The stick reboots.
   - One developer account can enable up to 20 devices, so one person can do it for the team.
4. `vega device list` should show the stick's serial number. Install: `npm run firetv -- <serial>`. The script uses the `armv7` build; if the install refuses the architecture, use the `aarch64` file in `build/` instead (Amazon's docs don't state which one the 4K Select uses).
5. Press select. The status should go to "thinking", then the agent's screen should appear.
6. **Not working by 12:45?** Open `<dashboard URL>/tv.html` in the stick's Silk browser and keep building. Come back to the native app after the first checkpoint.

## Gotchas

- Only one screen should poll `firetv-1`. `/commands` delivers each command once, so the native app and `tv.html` on the same id will steal from each other. Give the second screen `?device=firetv-2`.
- The agent's reply comes from `POST /events` with `askAgent`, which waits for the agent. The app shows "thinking" meanwhile and ignores new presses until it returns. Keep agent answers short.
- TV UI: nothing under 24 px, keep the 5% safe margin, big contrast. Judges read it on a Jumbotron.
- The manifest asks for the network service. If fetch fails on the device but works on the virtual device, check `manifest.toml` first.
- Package id is `com.hackkit.tv`. If several teams install on one shared stick, change it in `manifest.toml` and `package.json` scripts.
- The app was bundle-tested (Metro and Hermes build cleanly) but the final `.vpkg` packaging needs the Vega SDK, so the first full build happens on your laptop tonight.
