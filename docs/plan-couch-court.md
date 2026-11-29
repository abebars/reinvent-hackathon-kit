# Hack day plan: Couch Court (written 12:15 PT, Nov 29)

Prompt: "Unconventional and entertaining, in a technically novel way." One Amazon device (Fire TV, Vega OS) + at least one AWS service.

## The pick: Couch Court
The Fire TV becomes a courtroom for petty household crimes ("someone ate my leftovers", "he skipped the episode without me").
- Anyone in the room scans a QR code on the TV and files a case from their phone, with an optional photo as evidence.
- Three Strands agents argue it live on the TV: a Prosecutor, a Defense lawyer and a Judge. Each turn lands as a full-screen card (and a voice line on the laptop speaker if time allows).
- The audience is the jury: phones vote Guilty / Not guilty in a 20-second window. The tally animates on the TV.
- The Judge hands down a sentence, and the sentence is real: AgentCore Policy enforces it at the Gateway. "The defendant may not press OK for 5 minutes" means the remote's OK actually gets denied, and the TV shows the denial and the law it broke.
- Twist: the jury can pass a new law by plain English vote ("No spoilers after 9 pm"). It compiles to a Cedar policy and the Gateway enforces it from then on. The model never decides; the law does.

Why it wins
- Unconventional: a TV that puts the room on trial. Nobody else will build a courtroom.
- Entertaining: we put a judge on trial on stage, and the whole audience votes from their phones.
- Technically novel: multi-agent debate (Strands agents-as-tools), Bedrock vision reads the evidence photo, AgentCore Memory keeps a criminal record, and the sentence is enforced by AgentCore Policy, not by the prompt. Laws written in plain English become Cedar.

## Bee wearable: the star witness (added 12:16 PT)
The Bee "overheard" the crime. The Prosecutor calls `subpoena_bee` and reads its transcript back as testimony, so one Amazon device snitches and the other holds the trial. Make a staged "crime" conversation with the Bee early (by 12:45) so it has time to sync. If no Bee API is reachable, paste the Bee app's summary into the Evidence box on the phone page. Decide which one by 1:00.

## Backup: Grown-Up Mode (House Rules, silly pack)
The TV makes adults negotiate for their own screen time. The rule is set in plain English ("Ahmed gets 10 minutes of TV, documentaries only"), it becomes Policy, each OK press is a request, and exceptions go to the room's phones for a vote. Already designed in research/ideas-v3/house-rules-build-design.md, so it is the lowest risk swap if the courtroom slips. It shares 80% of the same build (phone page, approvals, Policy), so switching at 2:00 costs little.

## Official scoring (slide, 12:13 PT)
- Unconventional creativity 35: originality and audacity, something nobody expected, playful disregard for the obvious use case.
- Technical novelty 30: inventive use of the Amazon device and at least one AWS service, combined in a technically surprising way.
- Entertainment excellence 25: delight, humor, "wow" of the pitch and live demo.
- Device and service integration 10: device and AWS service essential, not bolted on.

## Weighted scores (our honest read)
| | Creativity /35 | Tech novelty /30 | Entertainment /25 | Integration /10 | Total |
|---|---|---|---|---|---|
| Couch Court | 30 | 24 | 22 | 8 | 84 |
| Grown-Up Mode | 21 | 21 | 16 | 8 | 66 |

## Changes because of the slide
- The remote becomes the courtroom (device novelty + integration): OK = gavel / testify, Back = "OBJECTION!" (interrupts the agent mid-argument, the other lawyer must respond), Play/Pause = "Order in the court" (freezes everyone), D-pad left/right = plead guilty / not guilty when the defendant holds the remote. Only the person holding the remote can object, so who holds it matters.
- The sentence is enforced on the device itself (AgentCore Policy denies the remote), so the device and AWS are the punchline, not decoration.
- Say "the TV that refuses to be watched" in the pitch: playful disregard for the obvious use case.
- Spend polish time on the funny parts (agent personas, verdict card, denial screen) over extra AWS services. Entertainment is 25 points.

## What we reuse from the kit
- Fire TV app (`devices/vega/app`) and its twin `web/dashboard/tv.html`: render `show` cards. Add a `verdict`, `tally` and `denied` card type.
- Device API Lambda + DynamoDB (`services/device_api/handler.py`): add `POST /cases`, `POST /votes`, `GET /court`.
- Strands agent on AgentCore Runtime (`app/agent/`): add the court agents and tools.
- CloudFront hosts the new phone page.
- House Rules Gateway/Policy design: same pattern, the "sentence" is the temporal deny.

## Seats (team of 5)
1. Agent lead: `app/agent/court.py`. Judge agent with Prosecutor and Defense as agents-as-tools, max 2 rounds each, every turn calls `device_send("show")`. Tool `read_evidence(photo)` via Bedrock vision. Memory: per-person record ("third offence this week").
2. Device/TV: new card types in `hackkit.ts::applyCommand` and `tv.html` (courtroom theme, gavel emoji, tally bar, red denial card). QR code on the idle screen.
3. Phone + API: `web/dashboard/court.html` (file a case, photo upload, Guilty/Not guilty buttons, pass-a-law box). Handler routes and a 20 s vote window in DynamoDB.
4. Infra + Policy: AgentCore Gateway with one mock tools Lambda (`press_ok`, `change_channel`, `sentence`). Policy: forbid `press_ok` for a sentenced person while the sentence row is active; `agentcore gateway policy generate --prompt` for jury laws. Fallback: the Lambda checks the sentence row itself (say so honestly).
5. Story + QA: 3 seed cases, the demo script, the 3-minute pitch, architecture slide, submission text, PRIOR_WORK.md update, rehearse twice, run `tv.html` fallback in Silk.

## Timeline (PT)
- 12:15-12:30 Everyone: `git pull && make doctor`, agree the card schema and the API routes (write them in `.kiro/steering/product.md`).
- 12:30-2:00 Build the happy path: case filed on phone -> 3 agent cards on TV -> vote -> verdict card. Sentence enforced in the Lambda for now.
- 2:00 Checkpoint. If the happy path does not run end to end, switch to Grown-Up Mode.
- 2:00-3:15 Gateway + Policy for the sentence, the pass-a-law twist, evidence photo, voice line, Memory record.
- 3:15 Feature freeze. Only fixes after this.
- 3:15-4:00 Two full rehearsals on the real Fire TV, record a backup video, submit (repo public, description, prior work list).
- 4:20-4:50 Lunch on stage. Judging later.

## Demo script (3 minutes)
1. (0:00) "Every home has crimes nobody prosecutes. Tonight, the TV does." Show the courtroom idle screen with the QR code.
2. (0:20) "Judges, scan this." A teammate files the case live: "One of the judges ate the last donut in the green room." Photo of an empty box as evidence.
3. (0:40) The Prosecutor reads the photo ("frosting residue, consistent with guilt"). The Defense argues back. The Judge agent sums up. All on the big screen. Mid-argument, a teammate hits Back on the remote: "OBJECTION!" and the Defense has to answer it.
4. (1:30) "Audience, you are the jury. 20 seconds." Phones vote. The tally fills the TV.
5. (1:50) Verdict: guilty. Sentence: "No OK button for 5 minutes." Hand the remote to the judge, they press OK, and the TV turns red: "Denied by AgentCore Policy, Statute 1." Show the Cedar line.
6. (2:20) The twist: the jury passes a law from their phones ("No spoilers after 9 pm"). It becomes Cedar live, and the next agent action is checked against it.
7. (2:40) One architecture slide: Fire TV, phones, API Gateway, Lambda, DynamoDB, AgentCore Runtime with three Strands agents, Memory, Gateway + Policy, Bedrock vision. "The model argues. The law decides." Close.

## Risks
- Agent turns take 5-10 s each: cap the debate at 3 cards, stream a "deliberating" card in between.
- Policy setup takes longer than planned: the Lambda fallback still gives a real denial. Say it plainly in the pitch.
- Venue Wi-Fi: phones need the CloudFront URL, so test with the venue network by 2:30. Backup: teammates' phones on hotspot.
- Vega sideload breaks: run `tv.html` in Silk on the Fire TV.
