# Ghost Channels: work split (5 pieces)

Five people, five Claudes, one flow. Read `docs/ideas/ghost-channels.md` for the idea and `docs/architecture-ghost-channels.md` (PR #10) for the diagram. This file says who builds what, the handoffs between pieces, and what "done" means.

**Clock (PT):** Bee go/no-go **1:15**. Checkpoint **2:15**: wake phrase to ghost card on the TV, end to end. Feature freeze **3:15**. Then rehearse, record a backup video, submit.

## Rules for working in parallel

- **Own your files.** Only edit the files listed under your piece. If you need a change in someone else's file, ask them.
- **Small commits, `make test` green before every commit,** as in `AGENTS.md`. Never commit secrets, `.env*`, account ids or Bee transcripts.
- **Only the infra owner (piece 2) runs `make deploy`,** after `git pull`. Everyone else tests locally and pushes.
- **Agree the contracts below in the first 15 minutes,** then build against them. Change a contract only by telling everyone.

## The contracts

The kit already has most of these. Items marked **new** need agreeing.

**1 to 2: Bee event into the API (exists, PR #10).** `POST /events` with the Bee payload, stored as `bee.utterance` from `bee-1`. The Lambda wakes the agent only when the line contains the wake phrase (`spirits`, env `WAKE_PHRASE`). The fallback page posts `{"deviceId":"bee-1","kind":"bee.utterance","data":{"text":"..."},"askAgent":true,"prompt":"..."}`.

**2 to 3: the agent call (exists).** `ask_agent(prompt, actor_id, session_id)` in `services/device_api/handler.py`. Use a stable session id for the whole demo so Memory keeps the ghosts' grudges.

**3 to the TV: commands (exists, plus new verbs).** A command is `{"id","deviceId":"firetv-1","action","params","ts"}` in the queue, sent from the agent with `device_send`. The TV fetches `GET /commands?deviceId=firetv-1`.

| action | params | status |
|---|---|---|
| `show` | `title`, `text`, `emoji`, `imageUrl`, `items` | exists |
| `theme` | `background`, `accent` | exists |
| `clear` | none | exists |
| `ghost` | `ghostId`, `name`, `state` (`appear`, `talk`, `idle`, `leave`), `imageUrl`, `text` | **new** |
| `speak` | `ghostId`, `audioUrl` | **new** |
| `nudge_cursor` | `durationMs` (the TV runs it by itself, and a judge's press cancels it on the device) | **new** |
| `flicker` | `durationMs` | **new** |

Anything the TV does not know shows as plain text, so a missing verb is visible, not silent.

**TV to cloud: remote presses (exists).** `POST /events` with `kind: "remote.press"` and `data: {key}`.

**Audio.** The agent calls Polly, saves the MP3 to S3, and sends a `speak` command with a presigned URL. The TV app plays the URL.

**Ghost art.** PNGs in `web/dashboard/ghosts/`, served by the existing CloudFront, used as `imageUrl`.

## Piece 1: Bee and input

**Goal:** a spoken line near the Bee reaches the API within about 15 seconds.

**You own:** `docs/bee-streaming.md`, a script for the Bee stream command, and the fallback page `web/dashboard/ask.html` (typed question, optional Nova Sonic voice via `app/voice/`).

**Do:**
1. Install the Bee command-line tool, log in off camera, turn on Developer Mode in the Bee phone app.
2. Run `bee stream --types new-utterance --json --webhook-endpoint "$API_URL/events"`, say "Spirits, is anyone here?", and time the lag on the dashboard timeline.
3. **Call go or no-go by 1:15.** Over about 15 seconds means the fallback page becomes the main path and the Bee becomes a stretch beat.
4. Build the fallback page so the demo works with no Bee.

**Done when:** a wake-phrase line from the Bee or the fallback page shows as a `bee.utterance` on the timeline.

**Also yours (nobody else has them):** consent from all five teammates and a heads-up to neighbouring cubes, the demo script, the pitch, the backup video and the submission.

## Piece 2: Backend, infra and deploy

**Goal:** a posted line reaches the agent, and the agent's commands reach the TV, on a deployed stack.

**You own:** `services/device_api/`, `agentcore/`, and the AgentCore Gateway and Policy setup.

**Do:**
1. **Review and merge PR #10 early,** since pieces 1 and 3 depend on the wake-phrase handler.
2. Deploy the team stack once and push `agentcore/.cli/deployed-state.json` so everyone can run `make vega-config`.
3. Permissions for the agent role: Polly, and an S3 bucket for audio with presigned URLs.
4. Gateway with `possess_remote` and `consent` tools, and a Cedar policy that denies `possess_remote` until consent is true.
5. **Check this first:** Cedar does not normally remember earlier calls, so verify how Policy will know consent was given (for example a consent row passed into the call). If it cannot, the tools Lambda checks the row itself, and we say so on stage.

**Done when:** a wake-phrase event produces an agent reply on the timeline, and a denied then allowed `possess_remote` call works from a test script.

## Piece 3: Agent

**Goal:** the right ghost answers in character, with a voice and a visual command.

**You own:** `app/agent/` (`prompts.py`, new `ghosts.py`, `tools/ghost.py`, `tools/polly.py`, tests).

**Do:**
1. A router agent that picks one of three original ghosts (a Victorian gossip, a failed magician, an afterlife middle manager) from the question, each with a persona, a grudge and a short reply of 25 words or fewer.
2. AgentCore Memory for grudges and who said what (`app/agent/memory/`).
3. For each reply: `device_send("firetv-1", "ghost", ...)` for the visual, then Polly with one voice per ghost, save to S3, and `device_send("firetv-1", "speak", {audioUrl})`.
4. Call `possess_remote` and `consent` through Gateway for the possession beat.
5. Keep pre-written filler lines so no wait is ever silent.

**Done when:** a test prompt "Spirits, who's haunting this room?" queues `ghost` and `speak` commands for at least two ghosts. Tests use fakes, no AWS calls.

## Piece 4: Fire TV app harness

**Goal:** the TV receives commands quickly and reports remote presses.

**You own:** `devices/vega/app/src/hackkit.ts`, `App.tsx`, their tests, and the command handling in `web/dashboard/tv.html`.

**Do:**
1. Handle the new verbs in `applyCommand()`: store `ghost`, `speak`, `nudge_cursor` and `flicker` in the screen state so piece 5 can render them.
2. Poll `GET /commands` faster (try 250 to 500 ms). A WebSocket is not planned.
3. `nudge_cursor` runs for its `durationMs` on the TV by itself, and any remote press cancels it at once, so the judge always wins.
4. Keep reporting remote presses as `remote.press` events.
5. Add tests in `src/__tests__/hackkit.test.ts` and run `make vega-test`.

**Done when:** a hand-posted `ghost` command changes the screen state on the virtual device.

## Piece 5: Ghost look and sound

**Goal:** the ghosts look alive and speak out loud on the TV.

**You own:** new files `devices/vega/app/src/Ghost.tsx` and `audio.ts`, `web/dashboard/ghosts/` (art), and the matching ghost drawing in `web/dashboard/ghost.js` for the browser twin.

**Do:**
1. Make the character art for three ghosts and a ghost-radar frame, before the event, with no image generation live. Pieces 3 and 4 need the `imageUrl`s early, so push placeholder art first.
2. Render the ghost states (`appear`, `talk`, `idle`, `leave`) with React Native's built-in `Animated`.
3. Play the `speak` audio URL in the Vega app. **Test this first,** because it is not yet verified. If the Vega app cannot play audio, use the browser twin or a laptop speaker and say so.
4. Stretch: mouth movement timed by Polly.

**Done when:** a hand-posted `ghost` plus `speak` pair shows the ghost and plays its voice on the virtual device.

## Integration

- **2:15 checkpoint:** from the Bee (or the fallback page), "Spirits, who's haunting this room?" produces ghost cards and voices on the TV.
- **If the checkpoint fails:** drop the possession beat before dropping the Bee or the voices.
- **Before the freeze:** one full run with the five people watching, then fix only what breaks.
