# Ghost Channels: suggested upgrades (12:50 PT)

Suggestions for Lyndon's plan (`docs/ideas/ghost-channels.md`, PR #8). Rescore of the Bee version against the slide weights (35/30/25/10), judges Swami Sivasubramanian and Jeff Barr:

| Judge | Creativity | Tech | Fun | Devices | Total |
|---|---|---|---|---|---|
| Swami | 28 | 19 | 21 | 9 | 77 |
| Jeff | 29 | 21 | 22 | 9 | 81 |
| Red team (after live failures) | 25 | 15 | 17 | 7 | 64 |

The gap is technical novelty (30 pts). "Agent routes to a persona, Polly reads it" is what most teams will build.

## Upgrades, best value first
1. **Bee stream go/no-go by 1:15.** Try the Bee CLI -> `bee_adapter.py` -> `POST /events` path and time the lag. If it is over ~15 s, make the typed/voice fallback the main path and keep the Bee for the stretch "ghost quotes the afternoon" beat.
2. **Ghosts fight for the remote: promote from stretch to core.** New `applyCommand` verbs (`nudge_cursor`, `flicker`) in `hackkit.ts` and `tv.html`. Rule for who wins a press: the judge's press always wins within 300 ms, the ghost nudges only between presses, so it reads as haunting, not lag. This is the moment the TV does something a chatbot can't.
3. **Rules of the afterlife (AgentCore Policy).** Give each ghost a `possess_remote` tool through AgentCore Gateway. A Cedar policy forbids it unless an `exorcism` / `consent` tool returned true in this session (the judge says "Spirits, you may enter"). The TV shows the raw DENY with the request id when a ghost tries early. Same pattern as the House Rules design (`research/ideas-v3/house-rules-build-design.md`). About +5 tech points and it is Swami's "agents you can trust" story.
4. **A ghost quotes the judges.** With Jeff's and Swami's OK, a ghost repeats something they said near the Bee earlier, checked word for word in code. Biggest laugh available. Keep raw transcripts off screen and out of the repo.

With 2 and 3 in, the estimate is about 82-84.

## Optimized flow (one demo, 3 minutes)

Principle: every beat shows one device doing something only it can do, and every agent wait is covered by a ghost bit, never a spinner.

**Setup before the pitch:** ghost art and Polly voices pre-made; three seed questions rehearsed; Bee worn by the host; Jeff/Swami asked if a ghost may quote them.

1. **0:00 Summon (Bee -> TV, 20 s).** Host to the Bee: "Spirits, who's haunting this room?" TV: ghost radar sweeps, three ghosts flicker in with name cards. While the agent thinks, the radar "picks up" signals (pre-made frames).
2. **0:20 First question from a judge (40 s).** Jeff asks near the Bee: "What's haunting you?" The router agent picks the Victorian gossip: card + Polly voice. Short answer (≤ 25 words) so TV and voice stay in sync.
3. **1:00 The interruption (25 s).** Second question; the afterlife middle manager answers, the gossip interrupts with a one-line card. Two agents in one turn, pre-written interruption lines as filler.
4. **1:25 The possession (40 s, the AWS beat).** The magician tries to "possess the remote": the TV cursor starts drifting on its own (`nudge_cursor`). Its `possess_remote` tool call hits AgentCore Gateway and the TV shows the raw Policy DENY + request id: "The afterlife has rules." Swami says the exorcism line "Spirits, you may enter"; the consent tool returns true, the same call is now ALLOWED, and the ghost takes the remote for 5 seconds (flicker, theme flip to ghost green). Jeff fights back on the D-pad; his press always wins.
5. **2:05 The callback (25 s, biggest laugh).** Last question; a ghost quotes something Jeff or Swami really said near the Bee earlier, timestamped. (Plan B: a teammate's line.)
6. **2:30 Close (30 s).** One architecture card: Bee -> device API -> Strands router on AgentCore Runtime -> Gateway + Policy -> Fire TV + Polly. Line: "The ghosts can say anything. They can only do what the rules allow."

**Build order (5 seats):**
- 12:50-1:15 Bee stream test (go/no-go) | ghost art + Polly voices | TV verbs `nudge_cursor`, `flicker`, ghost radar.
- 1:15-2:15 Router agent + 3 personas | Gateway with `possess_remote` + `consent` tools, Policy in ENFORCE | audio path (Fire TV or laptop).
- 2:15 Checkpoint: steps 1-3 run end to end from the Bee or the fallback.
- 2:15-3:15 Possession beat (step 4), callback (step 5), filler lines.
- 3:15 Freeze. Two full rehearsals, record a backup video.

**Fallbacks:** typed/Nova Sonic question page if the Bee lags; Policy denial replayed from a cached rehearsal result if Gateway is slow (say so on stage); `tv.html` in Silk if the Vega app fails.
