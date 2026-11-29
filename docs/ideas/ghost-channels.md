# Idea: Ghost Channels

**Status:** the team's pick. Prompt: "Unconventional and entertaining, in a technically novel way." Device: the Bee wearable plus the Fire TV. AWS: Bedrock AgentCore, Strands, Bedrock, Polly.

## One line

Someone says "Spirits, who's haunting this room?" near the Bee. The Fire TV summons petty, fictional ghosts, shows them as characters, and they answer questions out loud in their own voices.

> "I have watched over this house for 200 years. Nobody has ever cleaned behind that fridge."

The audience expects the secrets of death. Instead they get a ghost with a grudge about the fridge.

## The ghosts

Three pre-crafted, original characters with no real people behind them. Each has a persona, a grudge, a way of talking, a character image and a Polly voice. The files are in `app/agent/ghosts/`.

- **Boo-Launch:** a ghost of toy bricks who announces everything like a product launch, and has been in public preview since 1998.
- **Lagatha:** an always-right, always-late Victorian lady whose halo is still buffering.
- **Ghary:** the middle manager of the afterlife, with a clipboard, a rubber stamp and a backlog.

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

## Core: the ghosts fight for the remote

Ghosts reach into the TV. New verbs in `applyCommand()` in `devices/vega/app/src/hackkit.ts`, mirrored in `web/dashboard/tv.html`: `nudge_cursor` and `flicker`. The rule for who wins a press: the judge's press always wins within 300 ms, and the ghost nudges only between presses, so it reads as haunting and not lag. This is the moment the TV does something a chatbot can't.

## Core: rules of the afterlife (AgentCore Policy)

Each ghost gets a `possess_remote` tool through AgentCore Gateway. A Cedar policy forbids it unless a `consent` tool has returned true in this session, which happens when a judge says "Spirits, you may enter". If a ghost tries early, the TV shows the raw DENY with its request id. After the consent line the same call is ALLOWED, and the ghost takes the remote for about 5 seconds (flicker, theme flips to ghost green). Same pattern as the House Rules design in the repo. The line for the pitch: "The ghosts can say anything. They can only do what the rules allow."

From the suggestions in `docs/ghost-channels-upgrades.md` on PR #5.

## Open question: Bee to backend to TV

- **Go/no-go by 1:15:** try the Bee command-line tool into `bee_adapter.py` into `POST /events` and time the lag. If it is over about 15 seconds, make the typed or voice fallback the main path, and keep the Bee for a stretch beat.
- **The link:** per Avinash's notes (`docs/plan-bee-postmortem.md` on his branch), the Bee command-line tool can stream utterances as JSON, and `bee_adapter.py` posts them to `POST /events`. It needs the Bee phone app in Developer Mode and may lag. Unverified until someone tries it.
- **Trigger:** a wake phrase ("Spirits, ...") so the ghosts react to the question and not to every sentence the Bee hears.
- **Fallback:** a typed or spoken question from a laptop or phone page, using `app/voice/` (Nova Sonic), so the demo still works if the Bee is slow.
- **Where the sound plays:** the Fire TV app, if the Vega app can play audio, otherwise a laptop speaker or the browser twin `tv.html`. Needs a quick test.

## The judge asks the question

A judge can ask the ghosts anything, in front of the Bee. The ghost answers in character, on the TV and out loud. The audience watches the judge talk to a haunted television.

## Demo (about 3 minutes)

1. **Summon (20 s):** "Spirits, who's haunting this room?" The TV shows a ghost radar and the ghosts appear. Pre-made frames cover the wait.
2. **First question (40 s):** a judge asks a ghost a question. It answers in its own voice, in about 25 words or fewer.
3. **Interruption (25 s):** a second question gets the second ghost, and the first interrupts with a pre-written line.
4. **Possession (40 s):** a ghost tries to take the remote and the cursor drifts. Its `possess_remote` call is denied by Policy, and the TV shows the denial. A judge says the consent line, the same call is allowed, and the ghost takes the remote. The judge fights back on the D-pad and always wins.
5. **Close (30 s):** one architecture card, then the line about the rules.

Every wait is covered by a ghost line, never a spinner.

## Stretch ideas

- **Mouth movement:** Polly can return timing for mouth shapes, so the ghost's mouth moves with its voice.
- **Ghosts that know the afternoon:** a ghost quotes something a judge or teammate really said near the Bee, checked word for word in code, with their consent. Keep raw transcripts off screen and out of the repo.

## Fit to the scoring

- **Unconventional creativity (35):** a haunted TV you summon by talking to a wearable.
- **Technical novelty (30):** the weak spot, since "agent routes to a persona and Polly reads it" is what most teams will build. The remote fight and the Policy-gated possession are what lift it: agents whose tool calls change the real device, and rules that decide what the agents may do.
- **Entertainment (25):** the ghosts' personalities and their voices.
- **Device and service integration (10):** the Bee is the ear, the TV is the stage, and AgentCore runs the ghosts.

## Risks

- **Bee setup and lag.** Test the Bee link early and keep the fallback ready.
- **Privacy.** The Bee hears bystanders. Get all five teammates' consent, tell neighbouring cubes, react only to the wake phrase, and keep raw transcripts out of the repo and off screen.
- **Speed.** The TV polls once a second. Keep ghost lines short, and play a quick "the spirits are stirring" card while the agent thinks.
- **Character art.** Make the ghost images before the event starts, so no image generation happens live.
- **Gateway and Policy are the slowest part.** If they slip, replay a cached denial from rehearsal and say so on stage.
- **Overlap.** It shares the Bee and TV plumbing with the other plans, so the team's seats and hours are shared.
