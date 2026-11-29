# Backend API: every endpoint the stack listens on

One HTTP API (API Gateway) in front of one Lambda (`services/device_api/handler.py`), plus an MQTT topic. Piece 2 owns this. If the code and this page disagree, the code wins: tell piece 2.

## The live URLs (team stack `AgentCore-hackkit-default`, us-east-1)

**Base URL: `https://1aqpi6hisg.execute-api.us-east-1.amazonaws.com`**

| Call this | To |
|---|---|
| `POST https://1aqpi6hisg.execute-api.us-east-1.amazonaws.com/events` | send a presenter line or any device event |
| `GET https://1aqpi6hisg.execute-api.us-east-1.amazonaws.com/events` | read the timeline |
| `GET https://1aqpi6hisg.execute-api.us-east-1.amazonaws.com/commands?deviceId=firetv-1` | collect the TV's messages (test with `firetv-2`) |
| `POST https://1aqpi6hisg.execute-api.us-east-1.amazonaws.com/ask` | ask the agent and wait |
| Dashboard: `https://dfwcqgitz322r.cloudfront.net` | watch the timeline in a browser |

No stage, no API key. CORS allows any origin for `GET` and `POST` with `content-type`, so a browser page can call it directly.

These stay the same across deploys. They only change if the stack is deleted and created again. If a call fails with DNS or 404 errors, check the current one:

```bash
aws cloudformation describe-stacks --stack-name AgentCore-hackkit-default \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" --output text
```

> **The API has no auth.** Anyone with this URL can send lines that wake the agent and put ghosts on the stage TV. That's fine for today, but once the repo is public, so is the URL. The stack comes down after the event.

## At a glance

| Method and path | Who calls it | What it does |
|---|---|---|
| `POST /events` | Bee stream, fallback page, TV remote, any device | Stores an event. Wakes the agent when the rules below say so |
| `GET /events` | Dashboard, conductor, anyone watching | The timeline, newest first |
| `GET /commands?deviceId=` | The Fire TV (polling fallback) | Pending messages for one device, delivered once |
| `POST /ask` | Dashboard, `make smoke`, scripts | Asks the agent directly and waits for the reply |
| MQTT `hackkit/events/<deviceId>` | IoT devices | Same as `POST /events`, without waking the agent |
| WebSocket | The Fire TV | **Not built yet** (piece 2). See `docs/ws-contract.md`. Until then the TV polls `GET /commands` |

Bodies are JSON, at most 256 KB. Errors come back as `{"error": "..."}` with 400 (bad input) or 404 (unknown route).

## `POST /events`: send something that happened

Three body shapes are accepted.

### 1. A raw Bee line (what `bee stream --webhook-endpoint` posts)

```json
{ "type": "new-utterance", "data": { "utterance": { "text": "Ghosts, who's here?", "speaker": "speaker_1" }, "conversation_uuid": "c1" } }
```

The unwrapped form `{"utterance": {"text": "..."}}` works too. Either way it is stored as `kind: "bee.utterance"` from device `bee-1`. Sample: `contracts/bee-event.json`.

### 2. A line from any other input (fallback page, phone, `curl`)

```json
{ "deviceId": "bee-1", "kind": "bee.utterance", "data": { "text": "Ghosts, who's here?" }, "askAgent": true,
  "prompt": "Someone near the Bee said: \"Ghosts, who's here?\". Answer as the right ghost and show it on firetv-1." }
```

Sample: `contracts/ask-fallback.json`. **The easiest way to send a presenter line from anywhere is shape 1**, `{"utterance": {"text": "..."}}`, because it gets the wake-word and reply-window rules for free.

### 3. Any device event

```json
{ "deviceId": "firetv-1", "kind": "remote.press", "data": { "key": "select" } }
```

`deviceId` is required. `kind` defaults to `event`. Add `"askAgent": true` (and optionally `"prompt"`) to wake the agent. Sample: `contracts/event-remote-press.json`.

### When the agent wakes

| Rule | Detail |
|---|---|
| Wake words | A Bee line containing `ghost` or `spirits` (any case, anywhere in the line: "ghosts" counts). Env `WAKE_PHRASE`, comma separated |
| Reply window | For 45 s after a ghost asks the presenter something (a `ghost` message with `asks: true`), the next Bee line wakes the agent with no wake word. Once only: later chatter is stored, not answered. Env `REPLY_WINDOW_SECONDS` |
| `askAgent: true` | Always wakes it (shapes 2 and 3) |
| Anything else | Stored on the timeline only |

Every `bee-1` line, in either shape, uses one shared demo session (`DEMO_SESSION_ID`), so the ghosts remember the conversation. Other devices get a fresh session per call.

### Response

```json
{ "ok": true, "sk": "1796000000000#ab12cd34", "reply": null, "queued": true }
```

Status 202. **The agent runs in the background**: `queued: true` means it was started, and `reply` is always `null`. The answer appears on the timeline as `agent.reply` (or `agent.error`) a few seconds later, and the ghosts' messages appear in `GET /commands` for the TV. `queued: false` means the agent was not woken.

## `GET /events`: the timeline

`GET /events?since=<ms>&limit=<n>`

- `since`: a timestamp in milliseconds. Only items after it. Default: everything still kept (24 h).
- `limit`: default 50, at most 200.
- Newest first.

```json
{ "events": [ { "ts": 1796000000000, "deviceId": "bee-1", "kind": "bee.utterance", "source": "device", "data": { "text": "..." }, "sk": "..." } ] }
```

Kinds you will see: `bee.utterance`, `remote.press` and other device kinds, `user.prompt` (from `POST /ask`), `agent.reply`, `agent.error`, and `command.<action>` (`command.ghost`, `command.theme`, ...) for every message the agent sent a device. `source` is `device`, `user` or `agent`.

## `GET /commands`: messages waiting for a device

`GET /commands?deviceId=firetv-1`. `deviceId` is required (400 without it).

```json
{ "commands": [ { "v": 1, "id": "...", "seq": 3, "ts": 1796000000000, "deviceId": "firetv-1", "action": "ghost", "params": { } } ] }
```

- Up to 20 per call, oldest first.
- **Each message is delivered once**: the call deletes what it returns. If two clients poll the same `deviceId`, they split the messages. Use a test id (for example `firetv-2`) when testing, not the stage TV.
- Ghost messages expire after 2 minutes if nobody collects them (plain `device_send` commands, as in `make smoke`, after 1 hour), and the TV drops any message more than 2 minutes old anyway.
- The message format is the locked ghost protocol: `docs/ws-contract.md`. Items also carry the table's own `pk`, `sk` and `ttl` fields, which clients ignore.

## `POST /ask`: ask the agent and wait

```json
{ "prompt": "Ghosts, introduce yourselves.", "actorId": "dashboard", "sessionId": "optional-33-or-more-characters" }
```

- `prompt` is required. `actorId` defaults to `dashboard`. Without `sessionId`, every call is a new session.
- **Synchronous**: the response waits for the agent. API Gateway cuts it off at 30 s, so a long multi-ghost turn can time out here even though the agent finishes. For presenter lines, use `POST /events` instead.
- Stores `user.prompt` and `agent.reply` on the timeline.

```json
{ "reply": "the agent's final text" }
```

Status 200. The ghosts' messages still go to the TV through `GET /commands`, as with `POST /events`.

## MQTT: `hackkit/events/<deviceId>`

An IoT Core rule passes any message published to `hackkit/events/+` to the same Lambda, with the topic's last part as `deviceId`. The payload is `{"kind": "...", "data": {...}}`. It is stored on the timeline. It never wakes the agent. Needs IoT credentials from `devices/iot/provision.sh`.

## Try it

```bash
API=https://1aqpi6hisg.execute-api.us-east-1.amazonaws.com

# a presenter line, exactly like the Bee (wakes the ghosts: shows on the stage TV)
curl -s -X POST "$API/events" -H 'content-type: application/json' \
  -d '{"utterance":{"text":"Ghosts, what is for lunch?"}}'

# watch the timeline
curl -s "$API/events?limit=10"

# what a test TV would receive (does not touch firetv-1)
curl -s "$API/commands?deviceId=firetv-2"
```

To rehearse whole scenes and check the results, use `python scripts/ghost_conductor.py live --api "$API" --step` (see `docs/demo-scenes.md`).
