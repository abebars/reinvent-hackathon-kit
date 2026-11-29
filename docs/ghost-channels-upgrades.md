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
