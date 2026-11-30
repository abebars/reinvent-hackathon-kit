# Changelog

One line per meaningful change on game day (the AgentStop hook appends here).

- 13:17 infra: stack code now matches the live stack (named dashboard access control, MODEL_ID pinned), so deploys from main stop rolling back
- 13:46 infra: Bee API for the ghost scenes: "ghost" wake word, 45 s reply window, one demo session, async agent call (no 30 s cut-off), Polly + audio bucket for voices
- 14:05 infra: fallback-page and curl lines from bee-1 now share the demo session with Bee lines, so the ghosts keep the conversation
- 14:58 device: fully simulated séance page (web/dashboard/seance.html): ghosts, policy cards, flicker and cursor render on the TV, and Ahmed's spoken cue words move the show along (Bee, laptop mic or remote)
- 14:47 story: closing card on the séance page now sells it as game night where the TV plays back
- 14:31 infra: audioUrl limit 1000 -> 4096 in the contract (presigned Polly URLs were 1,450+ chars, so ghosts could not speak)
- 14:29 device: Bee runbook: make bee-stream (reconnects on drops) and make bee-latency (times door, Bee and agent); docs say the wake word is now "ghost"
- 14:35 device: bee-stream now pipes bee stream --json through bee_forward.py (the Bee CLI wants a body template for webhooks)
- 14:43 device: noisy-room filters for the Bee forwarder (BEE_KEYWORDS=demo, BEE_SPEAKER)
- 14:40 infra: agent call from the device API waits up to 110 s (was 60 s, a summon timed out during a deploy) and never retries
- 15:05 device: séance close now shows the 5-box architecture card (tools used) after the closing line
- 15:38 device: séance cut to fit a 5-minute slot (second question dropped, round banners added)
- 15:07 infra: one agent turn at a time per session; lines during a turn wait (newest kept) and run next, so the demo session cannot get stuck
- 15:40 infra: short API URL https://r2r.avinashdalvi.com (ACM cert, API Gateway custom domain, Route 53 alias); the execute-api URL still works
- 15:53 infra: dashboard at https://ghosts.avinashdalvi.com (ACM cert, CloudFront alias, Route 53 record); the cloudfront.net address still works
- 16:05 device: séance page finds the API from config.json on the deployed dashboard (no ?api= needed)
