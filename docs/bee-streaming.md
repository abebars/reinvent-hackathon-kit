# Bee -> AWS: streaming the Bee straight into API Gateway

## What Bee supports (docs.bee.computer, checked 1:05 PT)
- `bee stream` is the real-time feed. Flags: `--types <list>`, `--json`, `--webhook-endpoint <url>`, `--webhook-body <template>`. Event `new-utterance` = "A new transcript snippet was captured", payload `{"utterance":{"text","speaker"},"conversation_uuid"}`. Delivery is at-most-once: anything sent while disconnected is lost. (https://docs.bee.computer/docs/realtime)
- Cloud API: `https://api.developer.bee.amazon.dev`, Bearer token, SSE at `GET /v1/stream?types=new-utterance`. (https://docs.bee.computer/docs/api)
- The companion phone app cannot push to a URL (not documented). Developer Mode must be on (tap Version 5 times).
- Latency and rate limits are not documented. Measure it.

## Recommended path (no custom adapter)
The Bee CLI posts each utterance straight to our existing `POST /events`. The device API Lambda now recognises a raw Bee event, stores it as `bee.utterance` from `bee-1`, and wakes the agent only when the line contains the wake phrase (default `spirits`, env `WAKE_PHRASE`).

```bash
npm install -g @beeai/cli && bee login        # once, off camera
export API_URL=<ApiUrl from agentcore status>
bee stream --types new-utterance --json --webhook-endpoint "$API_URL/events"
```

If the webhook wraps the event (`{"type":"new-utterance","data":{...}}`) that works too. If Bee's default webhook body turns out to differ, set `--webhook-body` to send the event JSON as is.

```
Bee wearable -> phone app -> Bee cloud -> bee stream (laptop) --webhook--> API Gateway POST /events
  -> device API Lambda: store bee.utterance; if "spirits" in text -> ask_agent -> ghost on Fire TV
```

## Go/no-go test (by 1:15)
1. Run the command above. Say "Spirits, is anyone here?" next to the Bee and note the time.
2. Watch the dashboard timeline for the `bee.utterance` event. Lag under ~15 s = go. Over = use the typed / Nova Sonic fallback page as the main path and keep the Bee for a stretch beat.

## Later option: no laptop at all
A small always-on consumer (Fargate task, not Lambda) reads `GET /v1/stream` with a Bee token and posts to `/events`. Not worth building today: the token issuance for servers isn't documented and the laptop path does the same thing.
