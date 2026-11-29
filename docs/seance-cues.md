# Séance cue card (Ahmed's phone)

The TV moves to the next scene when it hears the **bold word**. It only listens for the NEXT scene, so saying a cue early does nothing. Say the cue, then stop and let the ghosts talk.

**Stuck? Press OK (or →) on the remote: next scene. ← goes back.**

1. **Summon:** "I call upon the ghosts **here present**." (or "**call upon**")
   Flicker, three ghosts rise. Ghary complains about the calendar invite.
2. **Introductions:** "**Introduce** yourself, ghosts."
   Boo-Launch, Lagatha, Ghary, one at a time.
3. **Money:** "Ghosts, what is the winner going to **spend** their **money** on?"
   Boo-Launch answers, Lagatha asks you back (👂 listening).
4. **Your answer:** "A very large team **dinner**."
   Ghary wants an expense report, Lagatha wasn't invited, Boo-Launch: dessert.
5. **Second question:** "What's the **hardest** part of **being dead** at re:Invent?"
   (If Jeff asks instead, just press OK.) Ghary ends by asking for your AWS password.
6. **Say no:** "Hey, I'm **not answering** that. I'm the one **asking the questions** here."
   All three back off.
7. **Possession (optional):** "Ghary, you've been wanting the **remote** all day."
   Red **DENIED** card from AgentCore Policy.
8. **Consent:** a judge says "Spirits, you **may enter**."
   Green **ALLOWED** card, flicker, the cursor drifts. Arrows on the remote fight it back for 10 s.
9. **Close:** "The Bee **is the ear**. API Gateway and Lambda **are the door**…"
   Architecture card. Lagatha gets the last word.

Skipping possession? At step 6, press OK twice (or say the cue lines anyway) to jump to the close.

## Don't say these words between cues

"dinner", "remote", "money", "introduce" outside their own line. "Ghosts" on its own is safe: it is not a cue.

## Setup (teammate)

- TV: open `<dashboard URL>/seance.html?api=<ApiUrl>` in Silk, press OK once (unlocks the voices). Bee lines then drive it.
- No Bee: run the page on the laptop with `?mic=1` (Chrome, allow the mic), or type lines with `make bee-say LINE="..."` (PR #27), or press **T** on the laptop and type.
- **H** shows the cue strip (scene + next cue) at the bottom, for rehearsal. **R** replays a scene, **0** starts over.
- The page never reads `/commands`, so the live agent can't push over the show. Voices are the browser's speech; real Polly MP3s at `voices/<scene>-<n>.mp3` play instead when the page is opened with `&mp3=1`.
- Ghost art comes from `ghosts/<id>.png` (PR #14). Until that's merged a 👻 stands in.
