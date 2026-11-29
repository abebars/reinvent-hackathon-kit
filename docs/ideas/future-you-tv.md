# Idea: Future You TV

**Status:** pitch idea for discussion. Not part of the one flow. Couch Court (`docs/plan-couch-court.md`) is the current pick, so this is an alternative.

## One line

The Fire TV broadcasts a documentary about your life ten years from now. Give it a decision you're weighing, and independent agents each live out a different future. Change the channel to watch a different version of you.

> "Netflix tells other people's stories. This television tells the stories of lives you haven't lived yet."

## What it does

1. **The decision.** A judge (or a teammate) says or types one decision they're considering, plus a few facts about themselves: age, job, city.
2. **The futures.** One agent per channel simulates a trajectory ten years out, in parallel. For example:
   - Ch 1: You retired early.
   - Ch 2: You founded a startup.
   - Ch 3: You moved to Italy.
   - Ch 4: You spent your entire retirement account buying NVIDIA.
3. **The broadcast.** Each channel shows a documentary-style segment: a fictional interview with your future self, news headlines from 2036, a "financial projection" lower third and the consequences.
4. **Channel surfing.** Left and right on the remote switch channels. Select asks a follow-up ("What happened to my friends?"), and that channel's agent answers in character.

Every segment is clearly labelled fiction. The money numbers are part of the joke, not advice. That's a rule in the prompt, and a stamp on screen ("Not financial advice. Not a real future.").

## How it maps to the kit

| Need | Kit piece |
|---|---|
| The documentary on screen | `device_send("firetv-1", "show", {title, body, emoji, ...})` for interview cards, headlines and lower thirds; `theme` gives each channel its own look |
| Channel switching | Remote presses (`left`, `right`, `select`) already reach `POST /events` from `devices/vega/app/src/hackkit.ts`, with `askAgent: true` |
| Independent futures | One Strands agent per channel in `app/agent/`, each with its own persona and trajectory, run in parallel |
| Remembering who you are | AgentCore Memory in `app/agent/memory/`, so every channel's future is built from the same facts you gave once |
| The model | Bedrock (Nova 2 Lite today, already deployed) |
| Narration (stretch) | Nova Sonic via `app/voice/`, so the future self speaks |
| Rehearsal without the TV | `web/dashboard/tv.html` mirrors the TV in a browser |

## Fit to the scoring

Prompt: "Unconventional and entertaining, in a technically novel way."

- **Unconventional creativity (35):** a TV that broadcasts lives you haven't lived. Channel surfing becomes the way you explore a decision.
- **Technical novelty (30):** several independent agents running different simulations of the same person, all reading from one shared memory, with the TV remote steering which one you see. Needs a sharper AWS angle to compete with Couch Court's Policy judge. One option: AgentCore Policy blocks any channel from giving real investment advice, and the TV shows the denial live.
- **Entertainment (25):** strong. Judges can supply their own decision, so every demo is different, and the NVIDIA channel is the laugh line.
- **Device and service integration (10):** the TV and its remote are the whole interface. Channels only make sense on a TV.

## Risks and open questions

- **Latency.** Generating four futures on demand is slow. Start all channels in parallel the moment the decision arrives, show a "Coming up next" card meanwhile, and keep the segments short.
- **Live input goes off the rails.** A judge's decision could be anything. Keep a set of pre-generated futures for one rehearsed decision as the fallback.
- **Sensitive topics.** Decisions about health, divorce or money can land badly on stage. The prompt keeps every future light, and the default demo decision is a safe one.
- **Overlap.** It uses the same seats and plumbing as Couch Court (Fire TV `show` cards, remote presses, Memory), so it competes for the same hours.
- **Build order.** One channel end to end first, then parallel channels, then remote switching, then narration.
