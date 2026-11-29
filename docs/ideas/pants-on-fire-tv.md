# Idea: Pants on Fire TV

**Status:** pitch idea for discussion. Not part of the one flow. Couch Court (`docs/plan-couch-court.md`) is the current pick, so this is an alternative, or a possible cold open or intro bit for it.

## One line

A fact-checker on the Fire TV behind us that interrupts our own pitch with corrections. The pitch is the demo.

> Us: "We've been working hard all afternoon."
> TV: "Fact check: their AI agents have been working hard."
>
> Us: "This could change millions of lives."
> TV: "Current user count: four. Three are on stage."

## What it does

1. Listens to what we say and picks out claims.
2. Checks each claim against facts we volunteer and things we said earlier, to catch contradictions and exaggerations.
3. Shows a breaking-news style verdict on the TV. Real corrections show their evidence. Jokes are marked as comic verdicts.

## The persona

A fake, original character: a deadpan "Chief Fact Officer" news anchor. It is not modelled on any real person, and there is no cloned voice or likeness. Every verdict starts with "Actually...". Name and look are still open.

## How it maps to the kit

| Need | Kit piece |
|---|---|
| Verdict on screen | `device_send("firetv-1", "show", {title, text, emoji})`, `theme` for the news look |
| Remembering earlier claims | AgentCore Memory in `app/agent/memory/` |
| Claim extraction, checking, comic delivery | Strands agent on Bedrock, new tool plus prompt in `app/agent/` |
| Hearing us | Nova Sonic via `app/voice/` from a laptop mic, or Bee transcripts if we can get them |
| Character states (idle, smirk, talking, caught you) | `applyCommand()` in `devices/vega/app/src/hackkit.ts`, mirrored in `web/dashboard/tv.html` |

## Fit to the scoring

Prompt: "Unconventional and entertaining, in a technically novel way."

- **Unconventional creativity (35):** a TV that heckles the people pitching it, and the pitch is the demo.
- **Technical novelty (30):** live claim extraction checked against what we said earlier. The weakest score here, so it needs a sharper AWS angle, for example a verdict that comes from a real policy or memory lookup, not only a model's opinion.
- **Entertainment (25):** the strongest point. Humor on stage, in the room, in real time.
- **Device and service integration (10):** the TV is the whole interface and Bedrock does the work, so both are essential.

## Risks and open questions

- **Speed is the joke.** Speech to claim to verdict to TV must land in a couple of seconds. The TV polls once a second, which adds up to one second.
- **Audio source.** Bee transcript access is unconfirmed. Fallback is a laptop mic through Nova Sonic, then typed or preloaded claims, stated clearly if we use them.
- **Overlap.** Couch Court already uses the Bee as a witness and the Fire TV as the stage. This idea shares that plumbing, so it competes for the same seats and hours.
- **Live room.** A mic on camera picks up everything. Keep a typed-claim fallback.
- **Build order.** Verdict pipeline first, character animation after.
