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

Couch Court: the Bee wearable overhears the crime, the Fire TV holds the trial on "Couch Court TV", the audience is the jury, and the judge is AgentCore Policy, not a model. "The model argues. The law decides."

## The one flow we demo (cut-down, after the 12:30 judge round)

Framing: "Couch Court TV", a live TV channel. Chyron along the bottom, "We'll be right back" commercial-break cards cover agent latency, D-pad switches between the Prosecution feed, Defense feed and Jury cam.

1. Cold open: a teammate "steals" a judge's water on stage (judge asked in advance). The Bee is "Exhibit B". Its transcript (pasted summary by default, API only as a bonus) is read back with timestamps.
2. Two Strands agents argue on the TV: Prosecutor and Defense. Defense opening is pre-scripted; only the OBJECTION round is live.
3. THE JUDGE IS CEDAR, NOT AN LLM. Every ruling is an AgentCore Policy decision on the agent's tool call, shown raw on screen (decision, policy text, request id).
4. Back on the remote = OBJECTION: the opposing agent's last tool call is re-run through Policy. Sustained only if Cedar actually denies it.
5. Audience votes guilty / not guilty on phones; tally on TV.
6. The twist and ending (one beat): the Bee testifies against our own team ("just hardcode the verdict"). A judge types the law "No team may hardcode verdicts", it compiles to Cedar live, and our own agent's next call is DENIED. We convict ourselves. "The only verdict we didn't hardcode is yours."

Build order: AgentCore Gateway + Policy first (working allow/deny on one tool by 1:30). Then agents, then TV channel cards, then voting.
Cut: separate discovery identities, multiple jury laws, LLM judge.
MUST-HAVE (from the 12:45 judge round, stolen from Avinash's Merge Court): the verdict is a real enforced action. Guilty -> Policy denies the defendant's `remote_press` tool; they press Back, nothing happens, the TV shows the raw DENY + request id. Not guilty -> the same call is allowed and the remote unlocks live. OBJECTION stays as a rules-of-evidence check on `present_evidence` inputs (e.g. timestamp, exhibit source), a real input-based Cedar condition.
Stretch: the twist puts a real commit from our repo on trial and the agent's real `merge_pr` call is denied by the new law.
Honesty: if script mode is used on stage, say so in one line.

Must-have fallbacks:
- Court record cache: Bee transcript and the Cedar allow/deny results from rehearsal stored in DynamoDB, replayed as "the court record" if Bee or Policy is slow.
- Hidden script mode: a secret remote combo switches every agent turn to pre-generated lines timed to the script. Rehearse the switch twice.

## Backup: Grown-Up Mode

The TV makes adults negotiate for their own screen time; plain-English rule becomes Policy; exceptions go to the room's phones for a vote. Same phone page, API and Policy pieces.

## Out of scope today

Anything not in "the one flow". Write new ideas in `docs/later.md` instead of building them.
