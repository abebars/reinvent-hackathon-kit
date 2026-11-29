# The Ghost Channels agent: skeleton (piece 3)

The Strands agent that runs on Bedrock AgentCore Runtime. It takes the presenter's line from the device API handler, picks a scene, and makes the ghosts speak by sending **messages in the locked protocol** (`docs/ws-contract.md`) to the Fire TV.

```
Bee --> bee stream --> POST /events --> device API Lambda --(async)--> AgentCore Runtime: this agent
                                                                         |
   plan_turn: which scene?  summon -> ghosts appear, no model needed      |
   other scenes -> Strands agent + ghost tools (list_ghosts, summon_ghosts, ghost_say)
                                                                         |
   ghost_say -> guard (25 words, clean, valid emotion) -> Polly voice -> contract.envelope + validate
                                                                         |
                          Fanout: command queue (+ timeline) and, when set, the WebSocket, same message id
                                                                         |
                                                                    Fire TV app
```

## The files (all in `app/agent/`)

| File | What it does |
|---|---|
| `contract.py` | Builds and validates every message. The agent never sends an invalid one |
| `scenes.py` | Reads the handler's sentence and classifies the presenter's line: summon, introduce, question, answer, decline |
| `director.py` | `plan_turn`: the scene, the reply window, and the fast path for summon |
| `prompts.py` | The system prompt (role, stage setting, the cast, rules, safety) and the per-scene instructions |
| `cast.py` | Loads the ghosts from `ghosts/`, or three placeholder ghosts until the team adds real ones |
| `stage.py` | What the agent can do: `summon` and `say`. Every message is checked, built and published here |
| `guard.py` | The last check on every line: 25 words, no blocked words, an allowed emotion, a safe fallback line |
| `publish.py` | The command queue, the WebSocket and a fan-out of both, with the same message id |
| `speaker.py` | Polly makes the MP3, S3 holds it, the URL goes in `audioUrl`. Off until `AUDIO_BUCKET` is set |
| `state.py` | The reply window after a ghost asks a question |
| `tools/ghost.py` | The three tools the model can call. Thin wrappers over `stage.py` |
| `main.py` | The AgentCore entry point. One turn at a time per session |
| `model/load.py` | The model, with an optional Bedrock Guardrail |

## How a turn works

1. The handler posts the line. `scenes.parse_prompt` pulls out the presenter's words and notes whether the handler woke the agent with a wake word or as an answer to a ghost's question.
2. `plan_turn` classifies the scene. **Summon** is handled at once with no model call: the ghosts appear.
3. Any other scene sends the model a short prompt: the scene, what the presenter said, and what to do. The model calls `ghost_say`, once or several times.
4. `ghost_say` checks the line, makes the voice, builds the message, validates it against the contract, and publishes it. A ghost that asks a question opens a reply window.

## Compatibility with what is in front of the agent

I checked the device API handler on `main`, PR #22 and the `avinash/kit-fixes` branch against this agent.

| Front end behaviour | This agent | Status |
|---|---|---|
| Wake words `ghost,spirits` | The scene is decided from the presenter's words, not the wake word | OK |
| Handler wraps the line in a sentence, in two shapes (wake, and "answered the ghost's question") | `scenes.parse_prompt` reads both, even if wrapped again as in `kit-fixes` | OK |
| Reply window is read from the **timeline**: the newest `command.ghost` item with `data.asks` and a recent `ts` | `QueuePublisher` writes exactly that item for every message | OK |
| That window only sees the **newest** ghost line | The prompt says a question must be the last `ghost_say` of a turn. The conductor checks it | OK, needs the rule kept |
| One demo session id for every Bee line (PR #22 extends it to fallback lines) | The agent is cached per session, and takes one turn at a time | OK |
| The handler starts the agent asynchronously and answers `queued: true` with no reply | The conductor accepts `queued`. The agent's summon returns text, other scenes the model's last message | OK |
| `AUDIO_BUCKET` env, Polly and S3 permissions, table read and write | `speaker.py` and `publish.py` use exactly those | OK |
| `GET /commands` delivers each command once and deletes it | The queue copy expires in 2 minutes, and the TV drops anything older (new rule in the contract) | OK |
| **No WebSocket API exists yet** | `WebSocketPublisher` is ready but off | **Missing** |
| The stack comment still says a `speak` command | Voice is `audioUrl` on the `talk` message now | Update the comment |

## Still needed from the people building the front end

1. **The WebSocket API** (piece 2): an API Gateway WebSocket API whose `$connect` writes `pk: ws#<deviceId>, sk: <connectionId>` into the shared table and whose `$disconnect` deletes it. Then give the agent `WS_ENDPOINT` (`https://<id>.execute-api.<region>.amazonaws.com/<stage>`) and the permission `execute-api:ManageConnections`. Until then the TV polls the queue and the demo still works.
2. **`ASSET_BASE_URL`** on the agent: the dashboard URL, so ghost images become absolute URLs. Optional, since the contract allows paths starting with `/`.
3. **A Bedrock Guardrail** (denied topics, profanity, and a prompt-attack filter), then `GUARDRAIL_ID` and `GUARDRAIL_VERSION` on the agent.
4. **The real ghosts** in `app/agent/ghosts/`. Until then the agent logs a warning and uses three placeholder ghosts. Never demo with those.

## Risks to test early

- **Bee snippets may split a sentence.** If "Ghosts, what will we spend the prize on?" arrives in two pieces, only the first may contain the wake word and the agent would answer half a question. Watch for it in the Bee go/no-go test. A short wait in the handler to join fragments would fix it.
- **Two lines close together** start two agent calls. This agent takes turns, but the order is not guaranteed.
- **`avinash/kit-fixes`** rewrites the handler prompt to say "Act on device_id bee-1". The ghosts ignore it, but it also adds a second `DashboardOac` that clashes with the one already merged.

## Settings

| Variable | Used for | Set by |
|---|---|---|
| `TABLE_NAME` | the queue, timeline and reply window | already set |
| `AUDIO_BUCKET` | Polly voices | already set |
| `MODEL_ID` | the model | already set |
| `WS_ENDPOINT` | the WebSocket publisher | piece 2, missing |
| `ASSET_BASE_URL` | absolute ghost image URLs | optional |
| `GUARDRAIL_ID`, `GUARDRAIL_VERSION` | Bedrock Guardrails | missing |
| `DEVICE_ID` | which TV (default `firetv-1`) | optional |

## Run and test

```bash
cd app/agent && python -m pytest -q          # fakes only, no AWS
python scripts/ghost_conductor.py selftest   # the conductor against a fake API
python scripts/ghost_conductor.py live --api <ApiUrl> --step   # a rehearsal against the real stack
```

## Not done yet

The possession beat (`possess_remote` through AgentCore Gateway and Policy), Bedrock Guardrail creation, the WebSocket API, and the real ghosts.
