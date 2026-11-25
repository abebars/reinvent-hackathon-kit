# Fire TV (Vega OS)

Fire TV devices on Vega OS run React Native apps built with the Vega SDK (2.0 is GA). The SDK installs on macOS or Linux only.

Fastest path on game day:

1. Install the SDK before Sunday and check it works: `vega --version`.
2. In Kiro, install the Amazon Devices Builder Tools so the agent knows Vega:
   `npx -y @amazon-devices/amazon-devices-buildertools-mcp@latest init-context --agent kiro --force`
   (proprietary license and anonymous telemetry: use it, don't commit its files. See `docs/KIRO_ADDONS.md`.)
3. Start from the Vega "Hello World" template, then make the app poll our API:
   - `GET {HACKKIT_API_URL}/commands?deviceId=firetv-1` every second, and render `say` / `show` commands full screen.
   - `POST {HACKKIT_API_URL}/events` with `{"deviceId":"firetv-1","kind":"remote.press","data":{"key":"select"},"askAgent":true}` when a remote button is pressed.
4. Test on the Vega Virtual Device first, then on the real stick.

Fallback: open the dashboard URL in the device's browser. It already shows every agent action live.

Older Fire TV and Fire tablets run Android-based Fire OS, a different toolchain. Check the model first.
