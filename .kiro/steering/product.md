---
inclusion: always
---

# Product: what we are building today

> GAME DAY. Build ends 4:00 pm PT; judging 5:00, winners 5:30. Checkpoint 2:15 (summon -> judge question -> interruption runs end to end). Feature freeze 3:15.
> Full plan: `docs/ideas/ghost-channels.md`. Scores and the optimized flow: `docs/ghost-channels-upgrades.md`.

## The surprise prompt

"Unconventional and entertaining, in a technically novel way." Every team must use one Amazon device as part of the application and incorporate at least one AWS service.

## Final judging criteria (from the slide)

- Unconventional creativity, 35 pts: originality and audacity of the idea: something nobody expected, with bold ambition and a playful disregard for the obvious use case.
- Technical novelty, 30 pts: inventive use of the required Amazon Device and at least one AWS service, combined in a technically surprising way.
- Entertainment excellence, 25 pts: delight, humor and overall "wow" factor of the pitch and the live demo.
- Device and service integration, 10 pts: the Amazon Device and AWS service are essential to the experience, not bolted on.

Judges named on the day: Swami Sivasubramanian and Jeff Barr.

## Our one-sentence pitch

Ghost Channels: talk to the Bee and the Fire TV summons petty ghosts who answer in their own voices, fight you for the remote, and can only do what AgentCore Policy allows. "The ghosts can say anything. They can only do what the rules allow."

## The one flow we demo (and nothing else)

1. Summon: "Spirits, who's haunting this room?" near the Bee; ghost radar, ghosts appear on the TV.
2. A judge asks a ghost a question; it answers on screen and in its Polly voice.
3. A second ghost interrupts.
4. Possession: a ghost's `possess_remote` call is DENIED by AgentCore Policy on screen; the judge says "Spirits, you may enter", the same call is ALLOWED, the cursor drifts, the judge fights back on the D-pad and always wins.
5. Callback (stretch, needs the judges' OK): a ghost quotes something a judge said near the Bee earlier.
6. Close with one architecture card.

## The devices

- Bee wearable (the ear): Bee CLI stream (`make bee-stream`) -> `POST /events`, wake word "ghost" ("spirits" still works). Go/no-go by 1:15; fallback is a typed or Nova Sonic question page.
- Fire TV on Vega OS (the stage): `show` cards with ghost art, `theme`, new verbs `nudge_cursor` and `flicker`; `tv.html` in Silk as fallback.

## Out of scope today

Anything not in the one flow. Write new ideas in `docs/later.md` instead of building them.
