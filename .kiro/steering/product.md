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

## Our one-sentence pitch

Couch Court: the Bee wearable overhears the crime, the Fire TV holds the trial, the audience is the jury, and AgentCore Policy makes the sentence real by locking the guilty person's remote. "The model argues. The law decides."

## The one flow we demo (and nothing else)

1. Someone scans the QR code on the TV and files a petty case from their phone (`court.html`), optionally with a photo.
2. The Prosecutor calls `subpoena_bee` and reads back what the Bee "overheard" as testimony, plus `read_evidence` on the photo (Bedrock vision). The Defense argues back. The Judge sums up. Each turn is a full-screen card on the Fire TV.
3. The remote runs the courtroom: OK = gavel, Back = "OBJECTION!" (interrupts, the other side must answer), Play/Pause = "Order in the court", D-pad left/right = plead guilty / not guilty.
4. The audience votes Guilty / Not guilty on their phones for 20 seconds; the tally fills the TV.
5. The Judge sentences ("No OK button for 5 minutes"). The defendant presses OK and the TV turns red: denied by AgentCore Policy, with the Cedar line on screen.
6. Twist: the jury passes a law in plain English ("No spoilers after 9 pm"); it becomes Cedar and is enforced from then on.

## The devices

- Fire TV on Vega OS: `devices/vega/app`, browser twin `web/dashboard/tv.html` (Silk fallback). New card types: `verdict`, `tally`, `denied`, `objection`.
- Bee wearable (the star witness): `subpoena_bee(query)` tool. If a Bee API is reachable, call it. Fallback that needs no API: paste the Bee app's conversation summary into the "Evidence" box on `court.html`, stored as the case's testimony. Decide by 1:00 which one we use.

## Seats

1. Agent: `app/agent/court.py` (Judge agent with Prosecutor and Defense as agents-as-tools, max 3 cards), tools `subpoena_bee`, `read_evidence`, Memory for criminal records.
2. TV: card types + remote mapping in `hackkit.ts::applyCommand` / `App.tsx` and `tv.html`, courtroom theme, QR on idle.
3. Phone + API: `web/dashboard/court.html`; `POST /cases`, `POST /votes`, `GET /court` in `services/device_api/handler.py`.
4. Infra + Policy: AgentCore Gateway, mock tools Lambda (`press_ok`, `sentence`), Policy forbidding `press_ok` while a sentence is active, jury laws via `agentcore gateway policy generate`. Fallback: Lambda checks the sentence row (say so honestly).
5. Story + QA: seed cases, Bee "crime" recording made early, demo script, pitch, architecture slide, submission, rehearsals.

## Backup: Grown-Up Mode

The TV makes adults negotiate for their own screen time; plain-English rule becomes Policy; exceptions go to the room's phones for a vote. Same phone page, API and Policy pieces.

## Out of scope today

Anything not in "the one flow". Write new ideas in `docs/later.md` instead of building them.
