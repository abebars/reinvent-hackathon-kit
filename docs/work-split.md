# Ghost Channels: work split (5 pieces)

Five people, five Claudes, one flow. Read `docs/ideas/ghost-channels.md` for the idea and `docs/architecture-ghost-channels.md` for the diagram. This file says who builds what, the handoffs between pieces, and what "done" means.

**Clock (PT):** Bee go/no-go **1:15**. Checkpoint **2:15**: wake phrase to ghost card on the TV, end to end. Feature freeze **3:15**. Then rehearse, record a backup video, submit.

## How the repo works with five people at once

The repo has no branch protection and everyone can push, so these rules are what keep five Claudes from overwriting each other. Paste this section into every Claude along with its piece.

### 1. Each piece owns separate files

Never edit a file outside your piece. If you need a change there, ask the owner.

| Piece | Owns (edit freely) |
|---|---|
| 1 Bee and input | `docs/bee-streaming.md`, `web/dashboard/ask.html`, `scripts/bee-stream.sh`, `TEAM.md`, `docs/demo-script.md`, `docs/pitch.md`, `docs/submission.md`, `PRIOR_WORK.md`, `.kiro/steering/product.md` |
| 2 Backend and infra | `services/device_api/`, `agentcore/` (including `agentcore/cdk/lib/cdk-stack.ts` and its lockfile), `contracts/` (except `emotions.json`; the locked `ws/` protocol changes only when pieces 3 and 4 agree) |
| 3 Agent | `app/agent/` (`contract.py` is the agent side of the locked protocol, the ghost files in `app/agent/ghosts/`, new files `ghosts.py`, `tools/ghost.py`, `tools/polly.py`, and the one line in `tools/__init__.py`), `app/voice/` |
| 4 TV harness | `devices/vega/app/src/protocol.ts` (the TV side of the locked protocol), `devices/vega/app/src/hackkit.ts`, `App.tsx`, `config.ts`, `src/__tests__/hackkit.test.ts`, `web/dashboard/tv.html` |
| 5 Ghost look and sound | New files only: `devices/vega/app/src/Ghost.tsx`, `src/audio.ts`, `web/dashboard/ghosts/` (art), `web/dashboard/ghost.js`, and `contracts/emotions.json` |

**Shared files with a single owner.** These are the likely conflicts, so only the named person edits them:

- `app/agent/tools/__init__.py` (the tool list): piece 3.
- `services/device_api/handler.py`: piece 2. Piece 1 asks for any change to the Bee handling.
- `web/dashboard/tv.html`: piece 4. Piece 5 gives piece 4 the one `<script src="ghost.js">` line to add.
- `.kiro/steering/team-memory.md`: append only. Run `git pull --rebase` right before you add to it.
- `README.md`, `Makefile`, `.github/`, `ruff.toml`: nobody, unless the team agrees first.

### 2. Branches and merging

- **One short-lived branch per piece,** named `p1-bee`, `p2-backend`, `p3-agent`, `p4-tv`, `p5-ghosts`. Create it from the latest `main`.
- **Merge to `main` every 30 to 45 minutes,** in small pieces, through a pull request. Merge when CI is green. The repo allows any merge method, so use the merge button's default.
- **Before you push:** `git pull --rebase origin main`, then `make test` and `make lint`. CI runs `ruff` and the tests on every push, so a push that fails them shows red for everyone.
- **Never force-push `main`,** never rewrite a branch someone else uses, never commit straight to `main` except for your own docs.
- **Keep the build green.** If `main` goes red, whoever broke it fixes it first, before new work.

### 3. Contracts are files, not chat

The handoffs are in `contracts/`: one sample JSON for each event and command. Piece 2 owns that folder. Each piece builds against the samples and writes its tests from them (the agent tests check the commands it emits match, the TV tests feed the commands in). If a contract has to change, the owner of the change edits the sample in a small PR and tells everyone, and the tests then show who needs to follow.

### 4. Local-only files

Two files exist only on your laptop and must never be committed. Hide them from `git status`:

```bash
printf '.kiro/steering/amazon_devices_get_started.md\ndevices/vega/app/package-lock.json\n.env.local\n' >> .git/info/exclude
```

`.env.local` is already ignored. The other two are from the Amazon tooling and the Vega install.

### 5. Deploying and secrets

- **Only the infra owner (piece 2) runs `make deploy`,** after `git pull`. A deploy from a laptop missing someone's work rolls that work back. Everyone else tests locally with `agentcore dev` and pushes.
- Piece 2 commits `agentcore/.cli/deployed-state.json` after the first deploy, so everyone else can run `make vega-config`.
- Never commit secrets, `.env*`, account ids or Bee transcripts. `make secrets` runs gitleaks.

### 6. Each Claude's first message

Give your Claude the section above, your piece's section below, and one line: "Only edit files owned by my piece. Check `contracts/` before changing any message shape. Commit small and run `make test` first."

## The contracts

The kit already has most of these. Items marked **new** need agreeing.

Sample payloads for every contract are in `contracts/`.

**1 to 2: Bee event into the API (exists on `main`).** `POST /events` with the Bee payload, stored as `bee.utterance` from `bee-1`. The Lambda wakes the agent only when the line contains the wake phrase (`spirits`, env `WAKE_PHRASE`). The fallback page posts `{"deviceId":"bee-1","kind":"bee.utterance","data":{"text":"..."},"askAgent":true,"prompt":"..."}`.

**2 to 3: the agent call (exists).** `ask_agent(prompt, actor_id, session_id)` in `services/device_api/handler.py`. Use a stable session id for the whole demo so Memory keeps the ghosts' grudges.

**3 to the TV: messages (locked, see `docs/ws-contract.md`).** The agent sends one JSON message per frame over a WebSocket, and puts the same message (same `id`) in the command queue as the polling fallback. The envelope is `{"v","id","seq","ts","deviceId":"firetv-1","action","params"}`. The agent builds and checks every message with `app/agent/contract.py`, and the TV parses them with `devices/vega/app/src/protocol.ts`. Both are tested against the samples in `contracts/ws/`.

| action | params | status |
|---|---|---|
| `ghost` | `state` (`appear`, `talk`, `idle`, `leave`), `ghostId`, `emotion`, `name`, `imageUrl`, `text`, `audioUrl`, `asks`, `listenMs`, `durationMs` | **new, locked** |
| `theme` | `background`, `accent` | exists |
| `clear` | none | exists |
| `nudge_cursor` | `durationMs` (the TV runs it by itself, and a judge's press cancels it on the device) | **new, locked** |
| `flicker` | `durationMs` | **new, locked** |
| `policy` | `decision`, `tool`, `rule`, `requestId` (the AgentCore Policy card) | **new, locked** |

A ghost's voice is the `audioUrl` on its `talk` message, so a line and its sound arrive together. There is no separate `speak` message.

**TV to cloud: remote presses (exists).** `POST /events` with `kind: "remote.press"` and `data: {key}`.

**Audio.** The agent calls Polly, saves the MP3 to S3, and puts a presigned URL in the `talk` message's `audioUrl`. The TV app plays it.

**Ghost art.** PNGs in `web/dashboard/ghosts/`, served by the existing CloudFront, used as `imageUrl`. One image per ghost: the emotion changes the colour, motion and face from `contracts/emotions.json`, not the picture.

**Ghost personalities and emotions.** The three ghosts (Boo-Launch, Lagatha and Ghary) are defined in `app/agent/ghosts/`. Each ghost's personality, life history, grudges, relationships, voice and allowed emotions will go in `app/agent/ghosts/` (one file per ghost from `_template.md`, plus an entry in `ghosts.json`), and the README there says how. The agent returns `{ghostId, emotion, text}` for every reply. The shared emotion list is `contracts/emotions.json`, and a test checks the two stay consistent.

## Piece 1: Bee and input

**Goal:** a spoken line near the Bee reaches the API within about 15 seconds.

**You own:** `docs/bee-streaming.md`, a script for the Bee stream command, and the fallback page `web/dashboard/ask.html` (typed question, optional Nova Sonic voice via `app/voice/`).

**Do:**
1. Install the Bee command-line tool, log in off camera, turn on Developer Mode in the Bee phone app.
2. Run `bee stream --types new-utterance --json --webhook-endpoint "$API_URL/events"`, say "Spirits, is anyone here?", and time the lag on the dashboard timeline.
3. **Call go or no-go by 1:15.** Over about 15 seconds means the fallback page becomes the main path and the Bee becomes a stretch beat.
4. The fallback page, `web/dashboard/ask.html`, is built (see `docs/browser-front-end.md`). Use it to rehearse while the Bee link is finished.

**Done when:** a wake-phrase line from the Bee or the fallback page shows as a `bee.utterance` on the timeline.

**Also yours (nobody else has them):** consent from all five teammates and a heads-up to neighbouring cubes, the demo script, the pitch, the backup video and the submission.

## Piece 2: Backend, infra and deploy

**Goal:** a posted line reaches the agent, and the agent's commands reach the TV, on a deployed stack.

**You own:** `services/device_api/`, `agentcore/`, the AgentCore Gateway and Policy setup, and `contracts/` (the sample payloads everyone tests against).

**Do:**
1. The Bee wake-phrase handler is already on `main` (PR #10). Check it works against the deployed stack.
2. Deploy the team stack once and push `agentcore/.cli/deployed-state.json` so everyone can run `make vega-config`.
3. Permissions for the agent role: Polly, and an S3 bucket for audio with presigned URLs.
4. Gateway with `possess_remote` and `consent` tools, and a Cedar policy that denies `possess_remote` until consent is true.
5. **Check this first:** Cedar does not normally remember earlier calls, so verify how Policy will know consent was given (for example a consent row passed into the call). If it cannot, the tools Lambda checks the row itself, and we say so on stage.

**Done when:** a wake-phrase event produces an agent reply on the timeline, and a denied then allowed `possess_remote` call works from a test script.

## Piece 3: Agent

**Goal:** the right ghost answers in character, with a voice and a visual command.

**You own:** `app/agent/` (`prompts.py`, new `ghosts.py`, `tools/ghost.py`, `tools/polly.py`, tests).

**Do:**
1. A router agent that picks the right ghost from the question. The three ghosts are in the registry in `app/agent/ghosts/`. Build the router against the registry so it works with whatever is there, and test it with a fake ghost. Load each ghost's personality, life history, grudges, emotions and voice from there, and reply as `{ghostId, emotion, text}` with text of 25 words or fewer. Read `app/agent/ghosts/README.md` first.
2. AgentCore Memory for grudges and who said what (`app/agent/memory/`).
3. For each reply: build a `ghost` `talk` message with `contract.ghost_params` and `contract.envelope`, run `contract.validate`, make the Polly voice (save the MP3 to S3) and put its URL in `audioUrl`, then send it over the WebSocket and the queue with the same `id`.
4. Call `possess_remote` and `consent` through Gateway for the possession beat.
5. Keep pre-written filler lines so no wait is ever silent.

**Done when:** a test prompt "Spirits, who's haunting this room?" sends valid `ghost` `talk` messages (with an `audioUrl` once a voice is set) for at least two (fake) ghosts. Tests use fakes, no AWS calls.

## Piece 4: Fire TV app harness

> **Update:** the "TV" is now a web page, `web/dashboard/tv.html`, shown in a browser and shared to the screen. Start with `docs/browser-front-end.md`. It says which file has the message spec and how the page connects. The Vega app below is optional.

**Goal:** the TV receives commands quickly and reports remote presses.

**You own:** `devices/vega/app/src/hackkit.ts`, `App.tsx`, their tests, and the command handling in `web/dashboard/tv.html`.

**Do:**
1. Handle the new verbs in `applyCommand()`: follow `docs/ws-contract.md`: parse, dedupe and order the messages, keep the stage and the talk queue, and keep `nudge_cursor`, `flicker` and `policy` state, so piece 5 can render them.
2. Poll `GET /commands` faster (try 250 to 500 ms). A WebSocket is not planned.
3. `nudge_cursor` runs for its `durationMs` on the TV by itself, and any remote press cancels it at once, so the judge always wins.
4. Keep reporting remote presses as `remote.press` events.
5. Add tests in `src/__tests__/hackkit.test.ts` and run `make vega-test`.

**Done when:** a hand-posted `ghost` command changes the screen state on the virtual device.

## Piece 5: Ghost look and sound

> **Update:** the ghosts are drawn on the browser page `web/dashboard/tv.html` (see `docs/browser-front-end.md`), so the Vega files below are optional.

**Goal:** the ghosts look alive and speak out loud on the TV.

**You own:** new files `devices/vega/app/src/Ghost.tsx` and `audio.ts`, `web/dashboard/ghosts/` (art), and the matching ghost drawing in `web/dashboard/ghost.js` for the browser twin.

**Do:**
1. Make placeholder art for one example ghost and a ghost-radar frame now, and real art once the ghosts are chosen, before the event, with no image generation live. Pieces 3 and 4 need the `imageUrl`s early, so push placeholder art first.
2. Render the ghost states (`appear`, `talk`, `idle`, `leave`) with React Native's built-in `Animated`, and show each `emotion` with its accent colour, motion and face from `contracts/emotions.json`. You own that file, so tune the values as you build.
3. Play the `audioUrl` from each `ghost` `talk` message in the Vega app. **Test this first,** because it is not yet verified. If the Vega app cannot play audio, use the browser twin or a laptop speaker and say so.
4. Stretch: mouth movement timed by Polly.

**Done when:** a hand-posted `ghost` `talk` message with an `audioUrl` shows the ghost and plays its voice on the virtual device.

## Integration

- **2:15 checkpoint:** from the Bee (or the fallback page), "Spirits, who's haunting this room?" produces ghost cards and voices on the TV.
- **If the checkpoint fails:** drop the possession beat before dropping the Bee or the voices.
- **Before the freeze:** one full run with the five people watching, then fix only what breaks.
