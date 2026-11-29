# Idea: Ghost Channels

**Status:** the team's pick. Prompt: "Unconventional and entertaining, in a technically novel way." Device: the Bee wearable plus the Fire TV. AWS: Bedrock AgentCore, Strands, Bedrock, Polly.

## One line

Someone says "Spirits, who's haunting this room?" near the Bee. The Fire TV summons petty, fictional ghosts, shows them as characters, and they answer questions out loud in their own voices.

> "I have watched over this house for 200 years. Nobody has ever cleaned behind that fridge."

The audience expects the secrets of death. Instead they get a ghost with a grudge about the fridge.

## The ghosts

Two or three pre-crafted, original characters with no real people behind them. Each has a persona, a grudge, a way of talking, a character image and a Polly voice.

- **The Victorian gossip:** knows everyone's business, disapproves of all of it.
- **The failed magician:** every answer is a trick that goes slightly wrong.
- **The afterlife middle manager:** still trying to organise the dead, action items included.

## How it works

1. **Hear:** the Bee picks up a question, for example the judge asking "Spirits, is anyone here?". A laptop loop streams the Bee's lines with the Bee command-line tool and posts them to the kit's device API as events.
2. **Match:** a Strands agent on Bedrock AgentCore reads the conversation, decides which ghost it is for (or who is "around us" for a room scan), and ignores anything without the wake phrase.
3. **Answer:** the agent replies in that ghost's voice, short enough to read on a TV.
4. **Show:** `device_send("firetv-1", "show", {title, text, imageUrl})` puts the ghost's character and answer on screen. The `theme` command sets the haunt.
5. **Speak:** Polly reads the answer in that ghost's voice.

```
Bee --> laptop loop --> device API --> agent (AgentCore) --> Fire TV card
                                              |-----------> Polly --> audio
```

## Open question: Bee to backend to TV

- **The link:** per Avinash's notes (`docs/plan-bee-postmortem.md` on his branch), the Bee command-line tool can stream utterances as JSON, and `bee_adapter.py` posts them to `POST /events`. It needs the Bee phone app in Developer Mode and may lag. Unverified until someone tries it.
- **Trigger:** a wake phrase ("Spirits, ...") so the ghosts react to the question and not to every sentence the Bee hears.
- **Fallback:** a typed or spoken question from a laptop or phone page, using `app/voice/` (Nova Sonic), so the demo still works if the Bee is slow.
- **Where the sound plays:** the Fire TV app, if the Vega app can play audio, otherwise a laptop speaker or the browser twin `tv.html`. Needs a quick test.

## The judge asks the question

A judge can ask the ghosts anything, in front of the Bee. The ghost answers in character, on the TV and out loud. The audience watches the judge talk to a haunted television.

## Demo (about 3 minutes)

1. "Spirits, who's haunting this room?" The TV shows a ghost radar and the ghosts appear.
2. A judge asks a ghost a question. It answers in its own voice.
3. A second question gets the second ghost, who interrupts the first.
4. A last question gets a ghost answering about something the Bee overheard today (stretch).

## Stretch ideas

- **Mouth movement:** Polly can return timing for mouth shapes, so the ghost's mouth moves with its voice.
- **Ghosts that know the afternoon:** a ghost quotes something the team really said near the Bee, checked word for word in code, with consent from all five.
- **The ghosts fight for the remote:** they nudge the cursor while the judge picks a side.

## Fit to the scoring

- **Unconventional creativity (35):** a haunted TV you summon by talking to a wearable.
- **Technical novelty (30):** Bee to AgentCore to a character on the TV, with an agent that routes to the right ghost and answers in that ghost's voice.
- **Entertainment (25):** the ghosts' personalities and their voices.
- **Device and service integration (10):** the Bee is the ear, the TV is the stage, and AgentCore runs the ghosts.

## Risks

- **Bee setup and lag.** Test the Bee link early and keep the fallback ready.
- **Privacy.** The Bee hears bystanders. Get all five teammates' consent, tell neighbouring cubes, react only to the wake phrase, and keep raw transcripts out of the repo and off screen.
- **Speed.** The TV polls once a second. Keep ghost lines short, and play a quick "the spirits are stirring" card while the agent thinks.
- **Character art.** Make the ghost images before the event starts, so no image generation happens live.
- **Overlap.** It shares the Bee and TV plumbing with the other plans, so the team's seats and hours are shared.
