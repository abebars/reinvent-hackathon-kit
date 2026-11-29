# The ghost protocol: agent to Fire TV (version 1)

**Status: locked for today.** The agent builds against this, and the Fire TV app builds against this. To change it, open a small PR that edits this file, `contracts/ws-message.schema.json` and the samples in `contracts/ws/`, and tell both owners.

```
agent (AgentCore) --- one JSON message per frame --->  WebSocket  --->  Fire TV app
        |                                                                 |
        +--- same message, same id, into the command queue ---> GET /commands (fallback)
                                                                          |
Fire TV remote presses -----------------------> POST /events  <-----------+
```

Everything the agent sends is a **message**. The TV renders messages and nothing else. The agent never talks to the TV any other way.

## Where the pieces live

| What | Where |
|---|---|
| This spec | `docs/ws-contract.md` |
| JSON Schema (structure) | `contracts/ws-message.schema.json` |
| One valid sample per message | `contracts/ws/*.json` |
| Emotion names and looks | `contracts/emotions.json` |
| Python side (builders and validator) | `app/agent/contract.py` |
| TypeScript side (types, parser, helpers) | `devices/vega/app/src/protocol.ts` |
| Browser side (parser, helpers, polling client) | `web/dashboard/protocol.js`, `web/dashboard/ghost-client.js`, and the guide `docs/browser-front-end.md` |

The code files are tested against the same samples, and a test checks that `protocol.js` and `protocol.ts` agree, so the sides cannot drift.

## Connection

**Today's setup:** the screen is a web page in a browser, and there is no WebSocket API yet, so the page **polls**. The page-side details, and ready-to-use `protocol.js` and `ghost-client.js`, are in **`docs/browser-front-end.md`**. The WebSocket below stays in the spec as an option for later.

- **WebSocket (primary):** `wss://<id>.execute-api.<region>.amazonaws.com/<stage>?deviceId=firetv-1`. The server sends text frames. Each frame is one message. The TV sends nothing except an optional keepalive text frame `ping` every 4 minutes. (Piece 2 confirms the exact URL and keepalive.)
- **Reconnect:** wait 1 s, 2 s, 4 s, then 5 s between attempts, forever.
- **Polling (today's main path; with a socket, the fallback while it is closed):** call `GET /commands?deviceId=firetv-1` every second. It returns the same messages, and **hands each one over once and then deletes it, so only one page may poll a device id**. Messages can arrive on both paths, so **always dedupe by `id`**.
- **Remote presses** go the other way, over HTTPS and not the socket: `POST /events` with `{"deviceId":"firetv-1","kind":"remote.press","data":{"key":"select"}}` (see `contracts/event-remote-press.json`).

## The envelope

```json
{ "v": 1, "id": "7d9f3a6c2b1e4f08", "seq": 12, "ts": 1796000000000,
  "deviceId": "firetv-1", "action": "ghost", "params": { } }
```

| Field | Type | Meaning |
|---|---|---|
| `v` | integer | Protocol version. Always `1`. If it is higher, ignore the message. |
| `id` | string | Unique message id. Dedupe on it. Keep the last 500. |
| `seq` | integer | Counts up as the agent sends. It breaks ties when `ts` is equal. Treat a missing `seq` as 0. |
| `ts` | integer | Milliseconds since 1970 when the message was created. |
| `deviceId` | string | Which TV. Ignore a message for another device. |
| `action` | string | What to do. One of the actions below. |
| `params` | object | The details for that action. |

**Order:** apply messages in order of `ts`, then `seq`, then `id`. **Stale messages:** drop a message whose `ts` is more than 2 minutes older than the TV's clock when it arrives. The queue hands each message over once, so a poll after the socket was down can deliver old lines, and replaying them would restart a finished scene. **Unknown things:** ignore an unknown `action`, an unknown param, a bad `v` or invalid JSON, log it, and carry on. Never crash. A frame is at most 4 KB.

## The actions

### `ghost`: the ghosts on stage

`params.state` says what is happening. `ghostId` and `emotion` are always required.

| Param | Type | Notes |
|---|---|---|
| `state` | `appear`, `talk`, `idle`, `leave` | required |
| `ghostId` | string | lowercase letters, digits and `-`, up to 40 characters |
| `emotion` | string | a name from `contracts/emotions.json`. An unknown name means `neutral` |
| `name` | string | up to 60 characters. **Required for `appear` and `talk`** |
| `imageUrl` | string | `https://...` or a path starting with `/`. **Required for `appear` and `talk`** |
| `text` | string | **Required for `talk`.** 1 to 200 characters, 25 words or fewer |
| `audioUrl` | string | optional, `https://...`, up to 3000 characters (an S3 presigned URL with a session token is about 1300): the ghost's voice for this line (MP3) |
| `voice` | object | optional hint for a TV that speaks the text itself: `voiceId` (string, such as a Polly voice name), `locale` (like `en-GB`), `rate` and `pitch` (0.5 to 2, where 1 is normal). Use what the device can do and ignore the rest |
| `asks` | boolean | optional, default false: the ghost asked the presenter a question |
| `listenMs` | integer 5000 to 120000 | optional, default 45000: how long to show "listening" after an `asks` line |
| `durationMs` | integer 1000 to 30000 | optional: how long to hold a `talk` line when there is no audio |

What the TV does:

- **`appear`:** the ghost enters the stage and floats in its idle look. If it is already on stage, just update its look. Several ghosts are on stage at once.
- **`talk`:** the ghost speaks. Highlight it, dim the others, show `text` in a speech bubble (a type-on effect is fine), animate talking and apply the `emotion` look. If `audioUrl` is set, play it. If there is no `audioUrl` and the TV can speak (the device's own text-to-speech, or the browser's speech synthesis), speak `text` instead, using `voice` as a hint if it can. If the TV can do neither, show the text and hold it for the timer. When the line is over, the ghost goes back to idle. If the ghost is not on stage yet, add it first from `name` and `imageUrl`.
- **`idle`:** return the ghost to its idle look with that `emotion`.
- **`leave`:** the ghost exits and is removed.

**The talk queue (important).** `talk` messages play **one at a time, in order**. Start the next one only when the current one is over. A line is over when its audio (or its local speech) ends, or after `durationMs`. If there is no `durationMs`, hold for `max(2000, 400 * wordCount)` ms. If the audio fails to load or play, use the same timer and carry on, and never stall. Hard cap: 30 seconds a line. `appear`, `idle` and `leave` apply immediately and do not wait in the queue.

**`asks`:** after that line is over, show a "listening" cue (for example an ear or a microphone) for `listenMs`, or until the next `talk` begins.

**Assets:** a path that starts with `/` is relative to the TV's asset base URL (the dashboard URL). An absolute `https://` URL is used as is.

### `theme`: the haunt colours

`params`: `background` and/or `accent`, each a hex colour like `#0B1410` or a colour name. At least one is required.

### `nudge_cursor`: a ghost drags the cursor

`params`: `durationMs` (500 to 10000). Move the focus on its own for that long. **The TV runs it locally, and any remote key press cancels it at once, so the judge's press always wins.**

### `flicker`: the screen flickers

`params`: `durationMs` (200 to 5000). Flicker the screen or the stage for that long.

### `policy`: the AgentCore Policy decision card

`params`: `decision` (`ALLOW` or `DENY`), `tool` (string, for example `possess_remote`), `rule` (string, up to 160 characters, shown to the audience), `requestId` (string, shown as is), and optionally `ghostId` and `holdMs` (2000 to 15000, default 6000). Show an overlay card: red for `DENY`, green for `ALLOW`, with the tool, the rule and the request id. It does not wait in the talk queue.

### `clear`: reset the stage

`params`: `{}`. Remove every ghost, empty the talk queue, cancel any nudge, and reset the theme.

## Rules for the agent (the sender)

1. Build every message with `app/agent/contract.py` and run `validate` before sending. An invalid message is never sent.
2. Send each message to the WebSocket and to the command queue with the **same `id`**.
3. `text` is 25 words or fewer. `emotion` is one of the ghost's allowed emotions. `asks: true` only on a line that ends with `?`.
4. `seq` goes up for every message from this agent.
5. Fill `voice` from the ghost's `voice` entry in `app/agent/ghosts/ghosts.json`, so a TV that speaks locally can still give each ghost its own voice. `audioUrl` is optional: the agent may send text only.

## What the TV teammate builds first

1. **Parse, dedupe, order** with `protocol.ts`: `parseMessage`, `Deduper`, `compareMessages`.
2. **Render the stage** from the samples in `contracts/ws/`, with no network. Feed them in order and check what you see.
3. **The talk queue** with timers only (no audio).
4. **Sound:** play `audioUrl`, or speak `text` with the device's own speech if it has one, with the timer as the fallback.
5. **`nudge_cursor`, `flicker`, `policy`** and the **listening** cue.
6. **The WebSocket** itself, with polling as the fallback, once piece 2 has the URL.

To test the TV without the agent, queue scripted messages with `python scripts/ghost_conductor.py puppet --table <TableName> --device firetv-2`.

## Not in version 1

Ghost-to-ghost state, a TV acknowledgement, and sending key presses over the socket. The `speak` action from the first work-split draft is gone: a ghost's voice is the `audioUrl` on its `talk` message, so a line and its sound can never arrive out of step.
