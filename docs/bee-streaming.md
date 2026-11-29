# Bee -> AWS: streaming the Bee straight into API Gateway

## What Bee supports (docs.bee.computer, checked 1:05 PT)
- `bee stream` is the real-time feed. Flags: `--types <list>`, `--json`, `--webhook-endpoint <url>`, `--webhook-body <template>`. Event `new-utterance` = "A new transcript snippet was captured", payload `{"utterance":{"text","speaker"},"conversation_uuid"}`. Delivery is at-most-once: anything sent while disconnected is lost. (https://docs.bee.computer/docs/realtime)
- Cloud API: `https://api.developer.bee.amazon.dev`, Bearer token, SSE at `GET /v1/stream?types=new-utterance`. (https://docs.bee.computer/docs/api)
- The companion phone app cannot push to a URL (not documented). Developer Mode must be on (tap Version 5 times).
- Latency and rate limits are not documented. Measure it.

## Recommended path (no custom adapter)
The Bee CLI posts each utterance straight to our existing `POST /events`. The device API Lambda now recognises a raw Bee event, stores it as `bee.utterance` from `bee-1`, and wakes the agent only when the line contains a wake phrase (default `ghost,spirits`, env `WAKE_PHRASE`; "ghosts" matches too), or when it is the first line within 45 s after a ghost asked the presenter a question.

```bash
npm install -g @beeai/cli && bee login        # once, off camera
make bee-stream                               # or: API_URL=<ApiUrl> ./scripts/bee-stream.sh
```

`scripts/bee-stream.sh` runs `bee stream --types new-utterance --json | scripts/bee_forward.py "$API_URL"` (each JSON line becomes one `POST /events`) and restarts it the moment it exits, because Bee delivers at most once and lines spoken while disconnected are lost. `QUIET=1` hides the transcript in the terminal (the screen is livestreamed). Ctrl-C stops it.

If the webhook wraps the event (`{"type":"new-utterance","data":{...}}`) that works too. Newer Bee CLIs refuse `--webhook-endpoint` without a `--webhook-body` template ("--webhook-body is required"), so we pipe `--json` through `bee_forward.py` instead. Any line it can't read is printed as "skipped", so the real shape shows up on screen.

```
Bee wearable -> phone app -> Bee cloud -> bee stream (laptop) --webhook--> API Gateway POST /events
  -> device API Lambda: store bee.utterance; if "ghost"/"spirits" in text (or it answers a ghost) -> async ask_agent -> ghost on Fire TV
```

## Latency test
1. Door only, ghosts stay asleep: `make bee-latency ARGS=--no-wake` (posts the same JSON `bee stream` sends and times it onto the timeline).
2. Door plus agent: `make bee-latency` (a ghost appears on the TV, so rehearsal only).
3. The real Bee, with `make bee-stream` running in another terminal: `make bee-latency MODE=bee`. Say "Ghosts, are you there?", press Enter as you finish, and it prints the Bee lag and the time to the agent's first action.
Bee lag under ~15 s = go. Over = type the lines instead: `make bee-say LINE="Ghosts, are you there?"` posts the exact JSON `bee stream` sends, so the wake word, the 45 s reply window and the demo session all behave the same.

## On stage
Every line with "ghost" or "spirits" in it wakes the ghosts, wherever the word is. Lines meant only for the audience must avoid both words while the stream runs, or start `make bee-stream` after them.

## Later option: no laptop at all
A small always-on consumer (Fargate task, not Lambda) reads `GET /v1/stream` with a Bee token and posts to `/events`. Not worth building today: the token issuance for servers isn't documented and the laptop path does the same thing.

## Noisy room
The Bee hears everyone. Two filters in `bee_forward.py` drop lines before they reach AWS:
- `make bee-stream BEE_KEYWORDS=demo` forwards only lines with a séance cue word or "ghost"/"spirits". Or list your own: `BEE_KEYWORDS="call upon,remote"`.
- `make bee-stream BEE_SPEAKER=<label>` forwards only one speaker. Every line prints its speaker label in `[...]`, so say a line, read your label, then restart with it. Only use this if the label stays the same across lines.
Dropped lines print as `dropped (...)`, so you can see the filter working. Also: wear the Bee high on your chest, face the crowd, and say cue lines slowly and a bit louder than normal.
