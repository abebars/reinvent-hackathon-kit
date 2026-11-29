# Hack day plan: Incident Report: Our Afternoon (written 12:28 PT, Nov 29)

Prompt: "Unconventional and entertaining, in a technically novel way." One Amazon device (Bee wearable) + at least one AWS service.

## The pick: the Bee writes our postmortem
The Bee on our table records the team's real conversations while we build. At the pitch, a "crash investigator" agent reads that record and delivers the official postmortem of our own afternoon.
- A laptop loop polls the Bee CLI and posts every new utterance, with the time it was *spoken*, to our device API. DynamoDB keeps the day's lines.
- At pitch time the investigator agent on Bedrock reads the whole afternoon and returns a structured incident report: timeline, root cause, contributing factors, best quotes (each with a timestamp), and awards like "Most Likely to Say It Works on My Machine".
- The report page fills the screen and Polly reads the verdict and the awards aloud.
- Nothing is invented and nothing is prepared: the material is what the team actually said over four hours. "At 2:47 PM, someone said 'it's only a small change'" beats any scripted joke.
- Line 1 of every report is the consent notice. It's the opening joke and the safeguard.

Why it wins
- Unconventional: the device judges the people building the app. Nobody else will make their own team the subject of the demo.
- Entertaining: the room laughs at real moments from the afternoon, and every judge has lived through the same postmortem at work.
- Technically novel: ambient conversation becomes a structured incident report that cites exact timestamps and quotes. Bee CLI, Lambda, DynamoDB, a Strands agent on AgentCore Runtime, Bedrock, Polly.

## Official scoring (slide, 12:13 PT)
- Unconventional creativity 35: originality and audacity, something nobody expected, playful disregard for the obvious use case.
- Technical novelty 30: inventive use of the Amazon device and at least one AWS service, combined in a technically surprising way.
- Entertainment excellence 25: delight, humor, "wow" of the pitch and live demo.
- Device and service integration 10: device and AWS service essential, not bolted on.

## Weighted scores (our honest read)
| | Creativity /35 | Tech novelty /30 | Entertainment /25 | Integration /10 | Total |
|---|---|---|---|---|---|
| Bee Postmortem | 31 | 22 | 22 | 9 | 84 |
| Couch Court (see `plan-couch-court.md`) | 30 | 24 | 22 | 8 | 84 |

The two tie on paper. Bee Postmortem is lower risk (one device, one data flow, no Gateway or Policy setup, no phones on venue Wi-Fi) but its punchline depends on the afternoon producing good quotes. Couch Court has more moving parts and a stronger live "wow". Pick by 12:45.

## What we reuse from the kit
- Device API Lambda + DynamoDB (`services/device_api/handler.py`): `POST /events` already stores timestamped lines (24 h TTL) and puts them on EventBridge. Add `spokenAt` and `speaker` to `data`.
- HTTP adapter (`devices/adapters/http_adapter.py`): template for `devices/adapters/bee_adapter.py`.
- Strands agent on AgentCore Runtime (`app/agent/`): add the investigator tool.
- CloudFront dashboard (`web/dashboard/`): the live timeline already exists. Add the report page.

## Seats (team of 5)
1. Device: `devices/adapters/bee_adapter.py`. Loop `bee conversations transcript <id> --since <epochMs> --json` (or `bee now --json`), dedupe by utterance id, `POST /events` with `kind: "bee.utterance"`, `deviceId: "bee-1"`, `data: {text, speaker, spokenAt}`. Handles Bee upload lag by always sending `spokenAt` from Bee, never arrival time.
2. Agent: `app/agent/tools/investigator.py`. Reads every `bee.utterance` for today from DynamoDB (paginate, not the 50-item `recent_device_events`), drops vetoed lines and non-team names, and returns JSON: `consent`, `timeline[]`, `rootCause`, `contributingFactors[]`, `quotes[{at, text}]`, `awards[{title, to, because}]`. Every quote must exist verbatim in the input (check in code, not just the prompt).
3. Dashboard + voice: `web/dashboard/report.html`: incident-report styling (severity badge, timeline, quote cards, awards). A "Run investigation" button calls `/ask`. Polly reads `rootCause` and the awards.
4. Infra: add Polly permission to the agent role, a `GET /report` route that returns the last report, and keep `make smoke` green.
5. Story + QA: consent from all five and a heads-up to neighbouring cubes, the veto list, the pitch, the backup segment, rehearsals, submission.

## Timeline (PT)
- 12:30-12:45 Everyone: decide Bee Postmortem vs Couch Court. If Bee: consents, Bee on and recording, `bee now --json` works on the laptop.
- 12:45-2:00 Happy path: adapter posting real lines, investigator returning JSON from seeded lines, report page rendering it.
- 2:00 Checkpoint. Real Bee lines flowing end to end. If the Bee CLI fails, switch the adapter to the backup segment and keep going.
- 2:00-3:15 Report polish (awards, quote cards, severity), Polly voice, veto list, quote verification.
- 3:15 Feature freeze. Only fixes after this. Run the investigator once on the real afternoon and check every quote with the team.
- 3:15-4:00 Two full rehearsals, record a backup video, submit.
- Final run of the investigator right before going on stage, so the last hour is in it.

## Demo script (3 minutes)
1. (0:00) "Every outage gets a postmortem. Today our afternoon gets one." Show the Bee on the table: "It has been listening since noon. With consent."
2. (0:20) Click "Run investigation" live. The deliberating card shows while the agent reads four hours of transcript.
3. (0:40) The report lands. Line 1: the consent notice. Then the timeline, with real timestamps.
4. (1:20) Root cause and contributing factors, in deadpan incident-report language. Polly reads the root cause aloud.
5. (1:50) The best quotes, each with its timestamp. The awards ceremony: Polly announces each one.
6. (2:30) Reveal: the dashboard timeline of every captured line and the agent trace showing which lines it cited. Architecture slide: Bee, laptop loop, API Gateway, Lambda, DynamoDB, EventBridge, AgentCore Runtime, Bedrock, Polly. "Nothing in this report was written by us."

## Risks
- Privacy: the Bee hears bystanders. Tell neighbouring cubes, get all five teammates' consent, drop non-team names in code, let each teammate veto any quote before the pitch. Raw transcripts never go in the repo or on screen.
- Bee CLI needs the iPhone app in Developer Mode and may lag: data accumulates for hours, so lag doesn't matter. Run the investigator at about 3:30 and again just before the pitch.
- Nova 2 Lite may invent quotes: verify every quote against stored lines in code and drop any that don't match.
- Thin material if the afternoon is quiet: the backup segment gets merged in, and we talk out loud while building.
