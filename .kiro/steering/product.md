---
inclusion: always
---

# Product: what we are building today

> GAME DAY. Build 12:00 to 4:00 pm PT. Checkpoint at 2:00 (switch to the backup if the happy path is not running). Feature freeze at 3:15. Full plan: `docs/plan-couch-court.md`.

## The surprise prompt

"Unconventional and entertaining, in a technically novel way." Every team must use one Amazon device as part of the application and incorporate at least one AWS service.

## Final judging criteria (from the slide)

- Unconventional creativity, 35 pts: originality and audacity of the idea: something nobody expected, with bold ambition and a playful disregard for the obvious use case.
- Technical novelty, 30 pts: inventive use of the required Amazon Device and at least one AWS service, combined in a technically surprising way.
- Entertainment excellence, 25 pts: delight, humor and overall "wow" factor of the pitch and the live demo.
- Device and service integration, 10 pts: the Amazon Device and AWS service are essential to the experience, not bolted on.

## Our pick: Ghost Channels (team decision, 12:44 PT)

Full plan: `docs/ideas/ghost-channels.md` (Lyndon, PR #8). Suggested upgrades and scores: `docs/ghost-channels-upgrades.md`.

Someone says "Spirits, who's haunting this room?" near the Bee. The Fire TV summons petty, fictional ghosts, shows them as characters, and they answer out loud in their own Polly voices.

## The one flow we demo

See "Optimized flow" in `docs/ghost-channels-upgrades.md`: Summon -> judge question -> interruption -> possession blocked by Policy then allowed by the exorcism line -> ghost quotes a judge -> close.

## The devices

- Bee wearable: the ear. Bee CLI stream -> `bee_adapter.py` -> `POST /events`, wake phrase "Spirits, ...". Fallback: typed or Nova Sonic question from a laptop/phone page.
- Fire TV on Vega OS: the stage. `show` cards with ghost art, `theme` for the haunt, browser twin `tv.html` in Silk as fallback.

## Superseded

Couch Court (`docs/plan-couch-court.md`, `docs/demo-script.md`) was the earlier pick and is kept only for reference.

## Out of scope today

Anything not in the Ghost Channels demo. Write new ideas in `docs/later.md` instead of building them.
