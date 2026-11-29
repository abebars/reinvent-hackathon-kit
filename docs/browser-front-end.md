# The browser front end: how it connects (start here)

The plan: the "Fire TV" is a web page, `web/dashboard/tv.html`, running in a browser on the presenting laptop and shared to the big screen. It speaks the same protocol a real Fire TV app would, so only the screen is different.

## Which file has the message spec?

**`docs/ws-contract.md`** is the spec. It lists every message the page receives, what each field means, and exactly what the page must do for each one. Read it before writing any code.

| File | What it is |
|---|---|
| `docs/ws-contract.md` | **The message spec.** The envelope, the six actions, the talk queue, the rules |
| `contracts/ws/*.json` | One valid sample of every message. Feed these into your page to test it with no backend |
| `contracts/ws-message.schema.json` | The same structure as a JSON Schema |
| `contracts/emotions.json` | The emotion names, each with a colour, a motion and a face |
| `docs/ghost-sprites.md` | Which sprite shows which emotion for each ghost (PR #24) |
| `web/dashboard/protocol.js` | Ready to use in the page: parse and check a message, sort, dedupe, timings |
| `web/dashboard/ghost-client.js` | Ready to use in the page: the polling loop and key reporting (below) |

## How the page talks to the backend

Two calls, and nothing else. There is **no WebSocket today**, so the page polls.

1. **Get messages:** `GET {api}/commands?deviceId=firetv-1`, once a second. It returns `{"commands": [ ...messages ]}`. Each one is a message from the spec.
2. **Report a key press:** `POST {api}/events` with `{"deviceId":"firetv-1","kind":"remote.press","data":{"key":"select"}}`.

Things that matter:

- **Only one page may poll a device id.** The backend hands each message over once and then deletes it, so a second tab on the same device id steals messages. For testing, use a different device id, like `?device=firetv-2`.
- **Never ask the agent from a key press.** The current `tv.html` sets `askAgent` when you press Enter or Space and sends a generic prompt. That would make the ghosts answer "the viewer pressed select". Leave `askAgent` out. `ghost-client.js` already does.
- **Browsers are allowed to call the API.** CORS is open (`*`, GET and POST, `content-type`). I checked this with a preflight request. Pages from `localhost`, the dashboard or a file all work.
- **Old messages are dropped.** The queue keeps a message about 2 minutes. The client ignores anything older, so a page that was paused does not replay an old scene.

## Run it

You need the **API URL**. Ask the infra owner, or run this (it needs `aws login --profile hack-login --region us-east-1`):

```bash
aws cloudformation describe-stacks --stack-name AgentCore-hackkit-default --profile hackathon --region us-east-1 \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" --output text
```

**Run it locally** (fast to change, no deploy):

```bash
cd web/dashboard && python3 -m http.server 8080
# then open http://localhost:8080/tv.html?api=<ApiUrl>&device=firetv-1
```

The page reads `?api=` and `?device=` (default `firetv-1`). On the deployed dashboard it reads `config.json` next to the page, so no `?api=` is needed. But changing the dashboard needs a `make deploy` (5 to 7 minutes), so work locally and deploy the final version.

**Ghost pictures:** a path like `/ghosts/boo-launch.png` is relative to the page's own origin, so the art must be in `web/dashboard/ghosts/` (Avinash's PR #14). Absolute `https://` URLs are used as they are.

## Wire it in

```html
<script src="protocol.js"></script>
<script src="ghost-client.js"></script>
<script>
  const client = GhostClient.start({
    api,                                   // the API URL, no trailing slash needed
    deviceId: device,                      // 'firetv-1'
    onMessage: (m) => handle(m),           // m.action is ghost, theme, nudge_cursor, flicker, policy or clear
    onStatus: (s) => { /* 'live' or 'offline' */ },
    onDropped: (reason, raw) => console.warn('dropped', reason, raw),
  });
  addEventListener('keyup', (e) => { /* map the key, then */ client.reportKey('select'); });
</script>
```

`onMessage` is called once per message, in the right order. The client has already dropped messages that are invalid, for another device, stale or repeated.

## What the page must do

Everything is in `docs/ws-contract.md`. In order of effort:

1. **The stage:** `ghost` with `appear` shows a ghost, `leave` removes it, `idle` calms it. Use `contracts/emotions.json` and `docs/ghost-sprites.md` for the look.
2. **The talk queue:** `ghost` with `talk` plays **one line at a time**. Show `text` in a bubble, animate talking, dim the others. A line ends when its audio ends, or after its timer, `GhostProtocol.talkHoldMs(params)`. If `asks` is true, show a listening cue for `GhostProtocol.listenMs(params)`.
3. **The rest:** `theme`, `nudge_cursor` (any key press cancels it on the page), `flicker`, `policy` (a red or green card), `clear` (reset the stage, do not reload the page).

## Audio in a browser

- **A browser blocks sound until the page has been clicked.** Add a "Start the show" button and click it once before the demo. Without it, the first ghost is silent.
- Play `audioUrl` with an `<audio>` element. If there is no `audioUrl`, you can speak `text` with the browser's `speechSynthesis`, using the `voice` hint. If neither works, just hold the line for the timer.
- Sound comes out of the laptop. When you share the screen, either share the tab with its audio, or let the room hear the laptop's speakers.

## Try it without the Bee: `ask.html`

While the Bee link is being finished, **`web/dashboard/ask.html`** stands in for it. Type what the presenter would say, and it posts to the same API in the same shape the Bee does, so the wake word, the reply window and the demo session all behave as they will on stage.

```bash
cd web/dashboard && python3 -m http.server 8080
# screen:  http://localhost:8080/tv.html?api=<ApiUrl>&device=firetv-1     (the page that shows the ghosts)
# input:   http://localhost:8080/ask.html?api=<ApiUrl>                     (this page, in another window)
```

- **The six demo lines are buttons** (summon, introduce, a question, an answer, another question, decline). Each sends straight away. Or type your own.
- **It tells you what happened.** A line with "ghost" or "spirits" in it wakes the agent. So does the first line after a ghost asks you something. Anything else only goes into the timeline, and the page says so.
- **A banner shows when a ghost is waiting for your answer**, with the seconds left. That is the handler's reply window, read from the same timeline.
- **"Wake the agent even without a wake word"** forces the agent to answer. Use it to test, not to rehearse.
- **It never reads `/commands`**, so it cannot steal messages from the screen page. It only reads `/events`. Keep exactly one `tv.html` open per device id.
- **Send one line at a time.** The reply window follows the *newest* ghost line, so a second line sent before the first scene has finished can close the window.

## Test without the agent

Queue scripted messages on a test device and open the page on that device. It needs the DynamoDB table name (`aws dynamodb list-tables --profile hackathon --region us-east-1`):

```bash
python scripts/ghost_conductor.py puppet --table <TableName> --device firetv-2
# page: http://localhost:8080/tv.html?api=<ApiUrl>&device=firetv-2
```

And when the agent is deployed, rehearse the whole thing end to end. The agent always sends to `firetv-1`, so use the default device here (and have your `tv.html` on `firetv-1` if you want to watch it). The conductor only reads the timeline, so it does not steal messages from the page:

```bash
python scripts/ghost_conductor.py live --api <ApiUrl> --step
```

## What today's `tv.html` does not do yet

It still handles only the old kit messages (`say`, `show`, `theme`, `clear`), polls without dedupe or the stale rule, sends `askAgent` on Enter, and reloads the page on `clear`. Replace its polling and key code with `ghost-client.js`, and add the ghost messages from the spec.
