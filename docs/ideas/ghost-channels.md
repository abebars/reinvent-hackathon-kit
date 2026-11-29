# Idea: Ghost Channels

**Status:** pitch idea for discussion. Not part of the one flow. Couch Court (`docs/plan-couch-court.md`) is the current pick, so this is an alternative.

## One line

A haunted Fire TV where you summon humorous fictional ghosts with petty unfinished business, then get dragged into their grudges.

> "I have watched over this house for 200 years. Nobody has ever cleaned behind that fridge."

The audience expects the secrets of death. Instead they mediate a flatshare dispute between ghosts.

## The ghosts

Original characters, no real people: a Victorian gossip, a failed magician, a middle manager still trying to organise the afterlife. Each has its own memory, motive and storyline. Summon two and they interrupt and argue with each other.

## The surprising interaction: the ghosts fight for the remote

When the judge picks a side, the ghosts reach into the TV and push the selection toward the answer they want. The highlight drifts, the screen flickers, the theme flips to ghost green. The two ghosts want opposite things, so they shove the cursor back and forth while the judge presses the D-pad against them. Whoever the judge sides with remembers it, and the other ghost holds it against them for the rest of the demo.

Closing beat: the ghosts sign a "Tenancy Agreement for the Afterlife", a card listing the judge's rulings as the house rules. It shows the memory working without explaining it.

## Demo (about 3 minutes)

1. A judge picks two ghosts from the TV with the remote.
2. The ghosts start their argument and interrupt each other.
3. The judge tries to take a side, and the ghosts fight them for the cursor.
4. The ruling lands, the other ghost sulks, and the agreement card appears.

## How it maps to the kit

| Need | Kit piece |
|---|---|
| Ghost cards and the agreement | `device_send("firetv-1", "show", ...)`, `theme` for the haunt |
| Cursor pushing and flicker | New verbs in `applyCommand()` in `devices/vega/app/src/hackkit.ts`, mirrored in `web/dashboard/tv.html` |
| Remote presses as evidence | `remote.press` events from the Vega app |
| Separate memories and grudges | AgentCore Memory in `app/agent/memory/` |
| Ghost characters and motives | Strands agents on Bedrock in `app/agent/`, one per ghost |
| Optional ghost voices | `app/voice/` (Nova Sonic) |

## Fit to the scoring

- **Unconventional creativity (35):** a haunted TV whose big reveal is a flatshare dispute.
- **Technical novelty (30):** agents whose tool calls change the real device UI and compete with the person holding the remote, which a chat window can't do.
- **Entertainment (25):** the ghosts arguing is the joke.
- **Device and service integration (10):** the TV and remote are the game, and Bedrock runs the characters.

## Risks and open questions

- **Overlap.** Two agents arguing on the TV is close to Couch Court's Prosecutor and Defense, so it competes for the same seats and hours.
- **Speed.** Keep pre-written ghost interruptions as filler so the ghosts never go quiet while the agent thinks. The TV polls once a second.
- **Cursor fight.** It needs a clear rule for who wins a press, or it will feel like lag. Needs a quick prototype.
- **Voice.** Start with quick-choice input. Open-ended voice needs an audio path we have not confirmed.
