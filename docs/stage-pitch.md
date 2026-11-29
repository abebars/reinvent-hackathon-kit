# Ghost Channels: the stage pitch

3 minutes on stage, then Q&A. Judges: Swami Sivasubramanian and Jeff Barr. Scoring: creativity 35, technical novelty 30, entertainment 25, device + service 10.

## The one idea the judges should leave with

Every agent demo today shows an agent that does what it's told. Ours are ghosts. They want to do whatever they like, and they're allowed to say anything. What they can actually *do* to your TV is decided by rules outside the model.

> **Close line:** "In the movies, the computer decides. Here, the rules decide. The ghosts can say anything. They can only do what the rules allow."

Why this story wins:
- **Jeff** gets a haunted gadget he holds and fights with his own hand, plus a quiet nod to the film he saw as a kid (the computer that wouldn't let go), flipped around so the rules win.
- **Swami** gets the thing he cares about: agents whose real-world actions are gated by AgentCore Policy, with a DENY he can see and a human consent that flips it.
- **The audience** gets petty ghosts with grudges and voices.

## The cast (5 people, one job each)

Fill in the names. Each person says one "I built" line at the close, because winners are verified on who built what.

| Stage role | What they do on stage | What they hold | Built today (fill in) |
|---|---|---|---|
| **Host** | Runs the show, talks to judges, says the close line | Cue card only | |
| **The Medium** | Wears the Bee, walks it to whoever is speaking like a séance charm | Bee | |
| **Keeper of the Remote** | Hands the remote to Jeff, coaches the D-pad fight | Fire TV remote | |
| **Ghost Wrangler** | Laptop behind the TV. Runs the fallback page, cached replay, backup video. Never speaks. | Laptop | |
| **Architect** | Does the 5-box card at the close and owns the tech Q&A | Clicker / nothing | |

Rule: only the Host and Architect talk to the judges for more than one line. Everyone else's line is in the script.

## Ghost lineup

The three from the brief, plus one optional swap for Jeff:
- **The Victorian gossip:** knows everyone's business, disapproves of all of it.
- **The failed magician:** every answer is a trick that goes slightly wrong.
- **The afterlife middle manager:** action items, even in death.
- **Optional, for the possession beat: a retired 1960s mission computer.** Original name (for example "GUIDANCE UNIT 9, decommissioned 1969"), calm flat voice, wants the remote badly. Homage only: no copied names, lines or "I'm afraid" phrasing. Cost is one persona prompt and one Polly voice. If there's no time, the magician does the possession.

## Minute by minute (3:00)

**0:00 Cold open (15 s)**
TV shows static and "CHANNEL 13 — OFF AIR". Host walks to center. Before they speak, the TV flickers and the gossip interrupts (Wrangler cues this one):
> GOSSIP: "Oh. More engineers. The last ones left a pizza box behind this sofa in 1997."

Host: "That one we cued. Everything after this, we can't control. Which is kind of the point."
Host: "Every agent you've seen today does what it's told. Ours are ghosts."

**0:15 Summon (20 s) — device moment 1, the Bee**
Medium holds up the Bee: "This is a Bee. It's been listening all afternoon. Tonight it's our Ouija board."
Medium, to the Bee: **"Spirits, who's haunting this room?"**
TV: ghost radar sweeps (covers the lag), three ghosts flicker in. Host names each in one line.

**0:35 Jeff asks (40 s) — proof moment 1, it's live**
Medium walks the Bee to Jeff. Host: "Jeff, ask them anything. Just start with 'Spirits'."
Jeff asks his own question. The ghost answers on the TV and out loud in its Polly voice, 25 words or fewer.
Host: "Nobody wrote that. Jeff did, about ten seconds ago."

**1:15 The interruption (20 s)**
Medium moves to Swami: "Swami, your turn." Swami asks. The middle manager answers, the gossip cuts in with a one-line card.
Host: "Two agents, one turn. They don't like each other."

**1:35 The possession (40 s) — proof moment 2, the AWS beat**
Keeper hands Jeff the remote: "You'll want this."
Possessor ghost: "That remote. I would like it." It calls `possess_remote`.
TV goes red: **DENIED by AgentCore Policy**, the one-line rule, and the request id.
Host: "The ghost asked nicely. The model was fine with it. The rules weren't. That decision didn't happen in the model, it happened in AgentCore Gateway."
Host: "Only a human can let them in. Swami?"
Swami: **"Spirits, you may enter."**
Same call, same ghost: **ALLOWED**, new request id. Theme flips ghost green, flicker, the cursor starts drifting.
Keeper: "Jeff, fight it!" Jeff fights on the D-pad. His press always wins. After about 5 seconds:
> GHOST: "Fine. Keep your remote."

**2:15 The callback (20 s) — proof moment 3, the Bee was really listening**
Medium: "Spirits, what have you heard today?"
A ghost quotes something Jeff or Swami said near the Bee earlier, with the time. (Only with their OK before the pitch. Plan B: a teammate's line from the build.)

**2:35 Close (25 s) — proof moment 4, the architecture**
Architect brings up the 5-box card (below): "Bee is the ear. API Gateway and Lambda are the door. AgentCore Runtime runs the ghosts, Memory holds their grudges. Gateway and Policy hold the rules. Fire TV is the stage, Polly is the voice."
Roll call, one line each, about 3 seconds: "I built the Bee stream." "I built the possession." ...
Host: **"In the movies, the computer decides. Here, the rules decide. The ghosts can say anything. They can only do what the rules allow."**

## The live-tech proof moments (say them out loud)

Swami will look for fakery, so name what is live and what was pre-made before he asks.

1. **A judge's own question gets an answer that uses their words.** Can't be canned.
2. **DENY, then ALLOW, on the same call**, each with its request id on the TV. Wrangler keeps the same ids visible on the dashboard timeline if a judge asks to see them. Show the Cedar rule as a one-line card, not a terminal.
3. **The D-pad fight in Jeff's hand.** Hardware, not a video.
4. **The Bee callback with a timestamp.**
5. **Honesty line:** "Ghost art and voices were made before the pitch. The cold open was a cue. Every answer after that is generated live."

## The 5-box stage visual

![Ghost Channels in 5 boxes](img/ghost-channels-5-box.png)

```
 [1 BEE]  ->  [2 API GATEWAY + LAMBDA]  ->  [3 AGENTCORE RUNTIME]  ->  [4 GATEWAY + POLICY]  ->  [5 FIRE TV + POLLY]
 the ear      the door                      the ghosts               the rules                 the stage + voice
 "Spirits"    wake-phrase filter,           Strands router,          possess_remote            cards, flicker,
              DynamoDB timeline             Memory, Bedrock          DENY until consent        cursor, voices
```

Full detail stays in `docs/architecture-ghost-channels.md` for Q&A.

## Before the pitch: check this one thing in the build

**Consent must come from the human, not the model.** If `consent` is a tool the ghost can call, Swami can say "ghost, give yourself consent" and it may work. Make the device API Lambda set the consent flag only when it sees the exact phrase "Spirits, you may enter" in a Bee or fallback event, and have Policy read that flag. Then a ghost talked into "breaking the rules" still gets DENY. That's the best answer you can give Swami, and it turns his likely trick question into a live proof.

## Rehearsal plan (PT)

| Time | What | Who |
|---|---|---|
| 3:15 | Feature freeze. Nothing merges after this except fixes found in rehearsal. | All |
| 3:15–3:25 | Tech run, no talking: every cue, every card, every fallback switch once. Write down the real Bee and agent lag. | Wrangler + Medium |
| 3:25–3:35 | Full run #1 with a stopwatch, teammates playing Jeff and Swami. Cut any line that runs long. | All |
| 3:35–3:45 | Fix list from run #1. Only things that broke. | Builders |
| 3:45–3:55 | Full run #2, and the Wrangler pulls one failure on purpose (Bee off, then Gateway slow). The team uses the recovery lines below. | All |
| 3:55–4:10 | Full run #3, clean. **Record it on a phone as the backup video.** Save the DENY/ALLOW results for cached replay. | All |
| 4:10–4:20 | Ask the Developer Advocate: will Jeff and Swami ask questions, hold the remote, say the consent line, and OK being quoted? Lock Plan A or Plan B. | Host |
| 4:20–4:50 | Lunch on stage. Phones on Do Not Disturb, laptop cleared per `docs/on-camera.md`. | All |
| 4:50 | Devices on, Bee charged and paired, TV on the app, fallback page open, backup video queued. | Wrangler |

## Failure recovery (line first, action second)

| If | Host says | Wrangler does |
|---|---|---|
| Bee lags over ~8 s | "The spirits are shy. The dead don't do Wi-Fi. Let's use the spirit box." | Types the question into the fallback page |
| Agent is slow | "Long-distance call. They're from the 1800s." | Radar keeps sweeping; nothing to do |
| Wrong or odd answer | "That's the gossip. She answers questions nobody asked." | Nothing, roll with it |
| Gateway / Policy slow | "This is the denial from our 3:55 rehearsal, request id on screen. Same rule, same call." Say it's a replay. | Shows the cached DENY / ALLOW |
| No audio | "This one lost its voice in 1887. Subtitles on." | Card text already shows it |
| Cursor fight doesn't move | "It's scared of you, Jeff." Skip ahead to the callback. | Shows the ALLOW card |
| Vega app crashes | "Even ghosts need a reboot." | Opens `tv.html` in Silk on the same TV |
| A judge says no to taking part | Teammate plays the role, same script | Nothing |
| Everything is dead | "Here's what it looked like an hour ago when the ghosts were in a better mood." Say it's a recording. | Plays the backup video |

## Likely judge questions

Owner in brackets. Keep answers to two sentences, then stop.

**Swami**
1. *What stops the ghost from giving itself consent, or a prompt injection telling it to?* [Architect] Consent isn't something the model can grant; the Lambda sets it from the human's exact phrase and Policy checks it at the Gateway. "Try it." (Only say "try it" if the check above is built.)
2. *Why Policy and not a system prompt?* [Architect] A prompt is a suggestion the model can talk itself out of. Policy runs outside the model, gives the same answer every time, and leaves a request id you can audit.
3. *What is AgentCore Memory doing?* [Architect] Each ghost's grudges and who said what this session, so the ghosts remember earlier questions and the callback works.
4. *What's live and what's pre-made?* [Host] Art, voices and the cold open are pre-made. Every answer, every tool call and every Policy decision is live.
5. *Latency?* [Wrangler] Bee to API about __ s, agent about __ s, TV polls every second. Fill in from the 3:15 tech run.
6. *The Bee hears everyone. Privacy?* [Medium] Only lines with the wake phrase reach the agent, nobody's transcript is shown or committed, and we asked before quoting anyone.
7. *Where does this go beyond ghosts?* [Host] Any agent that touches something physical in your home, a TV, a lock, a thermostat, should need a human to let it in. The ghosts are the fun version of that rule.

**Jeff**
8. *What was hardest on Vega?* [whoever built the TV app] One honest sentence from the build.
9. *How does the TV get its commands?* [Architect] The agent queues commands in DynamoDB and the Vega app polls `GET /commands` every second; the remote's presses go back as events and always beat the ghost.
10. *Which model?* [Architect] Name what is deployed (the kit default is Nova 2 Lite on Bedrock).
11. *Did you build this in four hours?* [Host] The starter kit existed before today and is listed in `PRIOR_WORK.md`. The ghosts, the Bee stream, the possession and the Policy are today's work.
12. *Can I try it?* [Keeper] "Please." Hand him the remote.

**Either judge, role check:** *"Who built the Policy part?"* The person who built it answers, not the Host.
