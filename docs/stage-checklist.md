# On stage: speed and reliability

It is a live demo, so it has to be quick and it has to work first time. This is what we measured, what can slow or break it, and the routine that makes both unlikely.

## How fast is it? (measured, not guessed)

| Step | Time | How we know |
|---|---|---|
| The model picks a ghost and writes a line | **about 1.5 to 4 s** per scene | The real agent, the real Nova 2 Lite and the three real ghosts, run six scenes three times |
| A ghost's voice (Polly) | **about 0.2 to 0.8 s** per line | The three real voices, three runs each |
| The summon scene | **instant** | It does not call the model |
| A long saved history in the model's context | **4 s became 20 s** | The same turn with 600 old messages. The agent now keeps only the last 16, which brings it back to **about 3 s** |

**Not measured yet, so time them in the first rehearsal:** the Bee delay, the agent's cold start, the TV page picking up a message (it polls every second, so up to 1 s), and the audio loading. The rehearsal prints the time for each scene: `python scripts/ghost_conductor.py live --api <ApiUrl> --step`.

Our estimate for the whole path, from the presenter finishing a line to a ghost speaking, is **about 4 to 7 seconds** once the agent is warm. Plan the pitch around that gap: the ghosts "think" while the presenter keeps talking, and the TV can show the ghost appearing first.

## What can slow it down or break it

| Risk | What happens | What to do |
|---|---|---|
| **The saved session keeps growing** | Every rehearsal adds to it, and a cold start reloads all of it | The agent trims it now. Before the show, **start a fresh session** (below) |
| **A cold start** | The first line after a quiet spell can take many seconds | **Warm it up** 5 minutes before, and again if nothing has run for 10 minutes |
| **A deploy near show time** | The agent is briefly unavailable. We saw read timeouts during one | **No deploys in the last 20 minutes.** After the final deploy, warm it up and run the full rehearsal |
| **The Bee splits a sentence** | Only the first piece has the wake word | Say "ghosts" at the start of a short line. Keep `ask.html` open as the fallback |
| **The Bee lags** | The ghost answers late | The same fallback. The go or no-go was 15 seconds |
| **Two lines sent at once** | The reply window can close, and the answers can arrive out of order | One line at a time. Wait for the ghost to finish |
| **Two TV pages open** | One steals the other's messages | Exactly one `tv.html` on `firetv-1`, on the presenting laptop |
| **No sound** | A browser blocks audio until the page is clicked | Click "Start" on the TV page, and test the room speakers |
| **A voice fails** | The line goes out as text only and the show goes on | Nothing to do |
| **The model is throttled** | A scene does not answer | Five people rehearsing share one account. Stop rehearsing 10 minutes before the show |
| **The venue Wi-Fi** | Slow or dropped polling | Use a phone hotspot. Everything is plain web calls |

## The routine

**Last deploy: at least 20 minutes before the show.** Then:

1. **T-15 min: start a fresh session** (infra owner). The saved history is keyed by one id, `DEMO_SESSION_ID`, so changing it gives the ghosts a clean slate. Change the value in `agentcore/cdk/lib/cdk-stack.ts` (for example to `ghost-channels-demo-session-0000000002`) and deploy, or, if there is no time to deploy, set that environment variable on the device API Lambda. The new session starts cold, so warm it up straight after.
2. **T-10: warm up.** Open `ask.html`, click 1 Summon and 2 Introduce, and watch the TV page. It also proves the voices and the sound.
3. **T-5: one full rehearsal** of the six scenes, with the room speakers on. Read the times it prints.
4. **T-2: reset the screen.** Reload `tv.html` so the stage is empty. Check exactly one `tv.html` is open, click "Start" for sound, and put `ask.html` on a second screen or a phone.
5. **On stage:** short lines starting with "ghosts". One at a time, and wait for the ghost to finish. If a scene has not answered in about 8 seconds, **type the same line into `ask.html`** and carry on as if nothing happened.
6. **If the agent is down:** play the backup video, or run the scripted show with `python scripts/ghost_conductor.py puppet --table <TableName> --device firetv-1` (get the table name and sign in to AWS beforehand).

## Before the show, check these on the day

- [ ] `aws login --profile hack-login --region us-east-1` works on the laptop you will debug from. The login lasts an hour.
- [ ] The latest `main` is deployed, and nobody has deployed since the full rehearsal.
- [ ] The Bee and its phone app are charged, the app is open, and every teammate has agreed to be recorded.
- [ ] The backup video exists and plays offline.
- [ ] Each ghost's art and voice are right: Boo-Launch (Joey), Lagatha (Amy), Ghary (Matthew).
