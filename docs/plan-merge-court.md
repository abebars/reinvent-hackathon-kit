# Hack day plan: Merge Court (written 12:40 PT, Nov 29)

Prompt: "Unconventional and entertaining, in a technically novel way." One Amazon device (Bee wearable) + at least one AWS service.

## The pick: a real pull request goes on trial
Every engineering team fights about code review. Merge Court puts one of our own pull requests from today on trial, with the Bee as the witness that heard the real argument.
- **The charge:** a teammate opens a real PR on this repo (ideally the one we actually argued about this afternoon) and files it with the court.
- **The evidence:** the Bee has recorded the team all afternoon (with consent). The agents read the real diff, review comments and CI result from GitHub, plus the Bee transcript of what was said about it.
- **The trial:** three Strands agents argue it live on the dashboard screen. The Prosecutor (the strict reviewer), the Defense (the author's lawyer) and the Judge. Each turn lands as a full-screen card, and Polly speaks it.
- **The verdict is real:** guilty means **AgentCore Policy denies the `merge_pr` tool call**, and the screen shows the denial and the "law" it broke. Not guilty means the agent **actually merges the PR on GitHub**, live.
- **Judges take part:** one judge is the jury tie-breaker, or files a charge of their own ("this PR has no tests").

Common review sins the court prosecutes (every judge has lived these):
- "LGTM" on a diff nobody read.
- 40 comments about a variable name.
- "It's only a small change" (800 lines).
- "Works on my machine."
- The PR that waited nine days for review.
- The 2 am "quick fix" straight to main.

Why it wins
- Unconventional: the AI puts the developers on trial, and the device that convicts them is the one they wore all afternoon.
- Entertaining: a room of engineers recognises every charge without explanation. "At 2:47 PM, the defendant said 'it's only a small change'" reads out a real quote with a real timestamp.
- Technically novel: real data from two sources (Bee transcript + GitHub diff), a multi-agent debate (Strands agents-as-tools), the verdict enforced by AgentCore Policy instead of the prompt, and a real GitHub action as the outcome.

## Official scoring (slide, 12:13 PT)
- Unconventional creativity 35: originality and audacity, something nobody expected, playful disregard for the obvious use case.
- Technical novelty 30: inventive use of the Amazon device and at least one AWS service, combined in a technically surprising way.
- Entertainment excellence 25: delight, humor, "wow" of the pitch and live demo.
- Device and service integration 10: device and AWS service essential, not bolted on.

## Weighted scores (our honest read)
| | Creativity /35 | Tech novelty /30 | Entertainment /25 | Integration /10 | Total |
|---|---|---|---|---|---|
| Merge Court | 30 | 26 | 24 | 9 | 89 |
| Couch Court (`plan-couch-court.md`) | 30 | 24 | 22 | 8 | 84 |
| Bee Postmortem (`plan-bee-postmortem.md`) | 31 | 22 | 22 | 9 | 84 |

Merge Court reuses about 80% of the Couch Court build (court agents, cards, Policy-enforced sentence) and swaps a household topic for one this audience lives every day.

**The integration question we must answer:** "Why not a laptop mic?" Because the Bee heard the *real* argument over *hours*, before anyone knew it would be evidence. Say that in the pitch.

## What we reuse from the kit
- Device API Lambda + DynamoDB (`services/device_api/handler.py`): `POST /events` stores Bee lines (24 h TTL). Add `POST /cases` and `GET /court`.
- Strands agent on AgentCore Runtime (`app/agent/`): add the court agents and tools.
- CloudFront dashboard (`web/dashboard/`): the live timeline exists. Add `court.html` for the trial cards.
- Couch Court's design for agents, cards and the Policy-enforced sentence (`plan-couch-court.md`).

## Seats (team of 5)
1. Device: `devices/adapters/bee_adapter.py`. `bee stream --types new-utterance --json` piped into a loop that posts each line to `POST /events` (`kind: "bee.utterance"`, `deviceId: "bee-1"`, `data: {text, speaker, spokenAt}`). Catch-up with `bee conversations transcript <id> --since <epochMs> --json` if the stream drops.
2. Agent: `app/agent/court.py`. Judge agent with Prosecutor and Defense as agents-as-tools, max 2 rounds each, every turn calls `device_send("show")`. Tools: `read_pr(number)` (diff, comments, CI), `bee_testimony(keywords, since)` (quotes with timestamps, verified verbatim in code), `merge_pr(number)`.
3. Dashboard + voice: `web/dashboard/court.html`: courtroom theme, one card per turn, verdict card, red "MERGE DENIED" card with the Cedar line. Polly reads each turn.
4. Infra + Policy: GitHub token in Secrets Manager (fine-grained, this repo only, contents + pull requests). AgentCore Gateway with `merge_pr` as a tool. Policy: forbid `merge_pr` while a guilty verdict row is active. Fallback: the tool Lambda checks the verdict row itself (say so honestly).
5. Story + QA: consent from all five and a heads-up to neighbouring cubes, pick the PR on trial, seed one "guilty" PR for the backup, the pitch, rehearsals, submission.

## Timeline (PT)
- 12:45 Decide. If Merge Court: consents, Bee on and recording, `bee login` done, `bee stream --json` shows lines.
- 12:45-2:00 Happy path: case filed -> agents read the PR diff -> 3 cards on screen -> verdict card. Merge enforced in the Lambda for now. Bee quotes can be seeded.
- 2:00 Checkpoint. Real Bee lines flowing and one full trial end to end. If not, drop the Bee quotes to the seeded backup and keep going.
- 2:00-3:15 Gateway + Policy for `merge_pr`, Polly voice, real merge on "not guilty", judge as jury.
- 3:15 Feature freeze. Only fixes after this. Pick the PR on trial and check every Bee quote with the team.
- 3:15-4:00 Two full rehearsals, record a backup video, submit.

## Demo script (3 minutes)
1. (0:00) "Every team has a pull request they fought about. Today, ours goes on trial." Show the Bee: "It has been listening since noon. With consent."
2. (0:20) File the case live: PR #N, charge: "it's only a small change." The court reads the real diff from GitHub.
3. (0:40) The Prosecutor opens: line counts, missing tests, and the Bee quote with its timestamp. The Defense argues back. Polly speaks each card.
4. (1:30) A judge is the jury: "Guilty or not guilty?"
5. (1:50) Verdict: guilty. The agent tries `merge_pr` anyway, and the screen turns red: "MERGE DENIED by AgentCore Policy. Statute 1: no merge after 'it's only a small change'." Show the Cedar line.
6. (2:15) Second, short case: a clean PR, not guilty, and the agent merges it live on GitHub. Show the merged PR.
7. (2:35) Architecture slide: Bee, laptop stream, API Gateway, Lambda, DynamoDB, AgentCore Runtime with three Strands agents, Gateway + Policy, Bedrock, Polly, Secrets Manager, GitHub. "The agents argue. The law decides." Close.

## Risks
- Privacy: the Bee hears bystanders. Tell neighbouring cubes, get all five teammates' consent, drop non-team names in code, let each teammate veto any quote. Raw transcripts never go in the repo or on screen.
- GitHub token: fine-grained, this repo only, in Secrets Manager, never on screen. Rotate after the event.
- The real merge on stage: only merge a PR we pre-checked, into a demo branch, never into `main`.
- Agent turns take 5-10 s each: cap at 3 cards, show a "deliberating" card in between.
- Policy setup takes longer than planned: the Lambda fallback still gives a real denial. Say it plainly in the pitch.
- Nova 2 Lite may invent quotes: verify every Bee quote against stored lines in code and drop any that don't match.
