# Couch Court TV: demo script (3 minutes, judges Swami Sivasubramanian and Jeff Barr)

Cast: Host (pitch lead), Bailiff (holds the Fire TV remote, hands it over), Stenographer (runs the laptop, owns the hidden script mode), Witness handler (wears the Bee on stage all day).
Ask our Developer Advocate before 3:30 whether Jeff and Swami are happy to take part. If not, teammates play both roles with the same script (Plan B lines in brackets).

## 0:00 Cold open (20 s)
TV shows the Couch Court TV ident and chyron: "LIVE: THE PEOPLE vs. JEFF BARR".
Host: "Every household has crimes nobody prosecutes. Tonight, the TV does. Welcome to Couch Court TV."
Host: "The defendant: Jeff Barr. The charge: crimes against everyone's reading list. Three thousand launch posts, and counting."
(Plan B: defendant is our teammate, charge "pushed to main on a Sunday".)

## 0:20 Hand over the device (10 s)
Bailiff hands Jeff the Fire TV remote. "This is your defense. Back means OBJECTION. Use it wisely."

## 0:30 Exhibit B, for Bee (25 s)
Witness handler holds up the Bee: "Our star witness has been listening all day."
TV: Exhibit B card with timestamped quotes from the Bee summary ("10:42, overheard: 'there's a new service launching, I have to write it up tonight'").
Prosecutor agent (TV card + voice): "The evidence is clear. The defendant cannot stop announcing things."

## 0:55 The defense and the OBJECTION (40 s, the one live loop)
Defense agent argues (scripted opening card).
Prosecutor tries to introduce more evidence (live tool call).
Host: "Jeff, now's your chance." Jeff presses Back. Gavel sound, full-screen "OBJECTION!".
The opposing tool call is re-run through AgentCore Gateway. TV shows the raw Policy decision: DENY, policy text, request id. "SUSTAINED. Ruled by AgentCore Policy, not by an AI."
Host: "The lawyers are AI. The judge is not. The judge is a rulebook the model cannot break."
(Every "we'll be right back" break card covers agent latency.)

## 1:35 The jury (20 s)
Host: "Audience, you are the jury. Scan the code. 20 seconds." Tally bar fills on TV.
Verdict card either way:
- Guilty: "Sentence: write one launch post about Couch Court." 
- Not guilty: "Acquitted. The reading list sends its regrets."

## 1:55 The twist (35 s)
Host: "One more witness." The Bee testifies against US: "13:14, overheard from the defendants' table: 'just hardcode the verdict.'"
Host: "Swami, you built the rulebook. Will you write us one law?" Swami types on the phone page: "No team may hardcode verdicts."
TV: plain English -> Cedar, compiled live, shown on screen. Our own agent's next call: DENIED.
Host: "Couch Court finds... Team us. Guilty."
(Plan B: a teammate reads the law; still compiles live.)

## 2:30 Close (30 s)
One architecture card: Fire TV remote + Bee -> API Gateway, Lambda, DynamoDB -> two Strands agents on AgentCore Runtime -> AgentCore Gateway + Policy (Cedar) -> back to the TV.
Host: "The model argues. The law decides. And the only verdict we didn't hardcode is yours."

## Fallbacks (Stenographer)
- Court record: rehearsal Bee transcript and Policy results cached in DynamoDB; replay as "the court record" if anything is slow.
- Hidden script mode: remote combo switches agent turns to pre-generated lines. Rehearse the switch twice.
- Fire TV app fails: tv.html in Silk on the same TV.
