# Changelog

One line per meaningful change on game day (the AgentStop hook appends here).

- 13:17 infra: stack code now matches the live stack (named dashboard access control, MODEL_ID pinned), so deploys from main stop rolling back
- 13:46 infra: Bee API for the ghost scenes: "ghost" wake word, 45 s reply window, one demo session, async agent call (no 30 s cut-off), Polly + audio bucket for voices
- 14:05 infra: fallback-page and curl lines from bee-1 now share the demo session with Bee lines, so the ghosts keep the conversation
- 14:58 device: fully simulated séance page (web/dashboard/seance.html): ghosts, policy cards, flicker and cursor render on the TV, and Ahmed's spoken cue words move the show along (Bee, laptop mic or remote)
- 14:47 story: closing card on the séance page now sells it as game night where the TV plays back
