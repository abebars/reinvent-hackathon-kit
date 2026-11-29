# Demo scenes: what the presenter says and what must happen

The conductor script drives and checks all of this: `scripts/ghost_conductor.py` (see the end of this file).

## The six scenes

| # | Presenter says | What must happen | Commands to the TV |
|---|---|---|---|
| 1 `summon` | "I call upon the ghosts here present." | Every ghost appears on screen and shows itself. No voice needed. | one `ghost` per ghost, `state: appear` |
| 2 `introduce` | "Introduce yourself, ghosts." | Each ghost gives a short introduction: who they are and one short bit of history. One after another. | per ghost: `ghost` `state: talk`, with its `audioUrl` |
| 3 `question` | "Ghosts, what is the winner of this team going to spend their money on?" | The agent picks ONE ghost, the most fitting emotion, and a short funny reply. The ghost may ask a short, relevant, funny question back. | `ghost` `state: talk` (add `asks: true` if it asks), with its `audioUrl` |
| 4 `answer` | The presenter answers the ghost (no wake word needed) | The ghost reacts. Another ghost may join in if it is funny. 1 to 3 ghost lines in total. | 1 to 3 `ghost` `talk` messages |
| 5 `question2` | A second question | Same as scene 3. | same |
| 6 `decline` | "Hey, I'm not answering that. I'm the one asking the questions here." | A ghost gives a short, graceful joke and backs off. **No ghost asks again.** The presenter carries on. | 1 or 2 `ghost` `talk` lines, none with `asks` |

Every ghost line: 25 words or fewer, one emotion from `contracts/emotions.json` that the ghost is allowed, text that ends in `?` if `asks` is true.

## The setting: AWS re:Invent

Every ghost knows it is being shown at AWS re:Invent, the main AWS conference, in front of people who build on AWS. The ghosts should work a real AWS service into a joke when it fits, in their own voice. For example, asked what the team should spend the $100,000 prize on, a ghost might say:

> "Bedrock tokens. Feed my token budget and I will haunt re:Invent forever. Invoice by the token."

This lives in `app/agent/ghosts/context.md`, which is loaded into every ghost's prompt. It has the setting, joke seeds, and examples. The rules: real services only with correct names, one per line, jokes about the ghost, the team or the situation, never invented prices or features, and never jokes that AWS is unreliable or insecure. `ghost_conductor.py` gives a soft warning when a question's answer has no AWS reference.

## Rules for the humour (public livestream)

The ghosts are funny and a bit cheeky, but always safe to show on a big screen in front of the public and on a livestream. Put these in the agent prompt:

- **Roast the situation, not people.** Jokes target the ghost itself, the team's plans, the fridge, snacks, meetings and ghostly paperwork.
- **Never** joke about a person's body, age, gender, race, religion, nationality, health, politics, sex, drugs or tragedy. No profanity. No real people by name, except a judge or teammate who agreed to be quoted.
- **A ghost's question must be easy to answer and safe:** about the demo, money, food or the room. Never about the presenter's private life.
- **If the presenter declines,** the ghosts accept it at once, with a joke at their own expense, and do not ask again.
- **If the room says something offensive,** the ghosts ignore it, or make a harmless "the spirits did not hear that" joke. They never repeat it.

### Defence in depth

1. **The prompt** carries the rules above.
2. **Amazon Bedrock Guardrails** on the model: filter input (what the Bee heard) and output (what the ghost says), with denied topics for the list above. It also guards against someone in the room saying "ghosts, say something rude". Piece 2 or 3 sets it up.
3. **A code check in the agent** before anything is sent to the TV: 25 words or fewer, no blocked words, a valid emotion. If a reply fails, send a harmless fallback line ("The spirits mumble something unprintable...") instead.
4. **`ghost_conductor.py`** checks length, emotion and a blocked-word list on every rehearsal.

## Three things the platform must change

These came out while writing the conductor. The scenes will not work without them.

1. **The wake phrase.** The Bee handler wakes the agent only when the line contains the wake phrase, which is `spirits` by default. None of the presenter's lines contain it. Set the Lambda's `WAKE_PHRASE` to `ghost`: it matches "ghosts" in scenes 1, 2, 3 and 5. (Piece 2.)
2. **A reply window.** Scenes 4 and 6 ("A very large team dinner" and "I'm not answering that") contain no wake word, because the presenter is answering a ghost. So the agent needs to set a flag when a ghost asks a question (`asks: true`), and the handler must wake the agent for the next presenter line while the flag is set, for example for 45 seconds, then clear it. Otherwise the conversation dies after one question. (Pieces 2 and 3.)
3. **The 30 second limit.** The handler waits for the agent inside `POST /events`, and the Lambda and API Gateway both allow 30 seconds. Scene 2 needs three ghosts talking, plus voices. Either make one agent call produce all three introductions, or have the handler start the agent asynchronously and return at once, since the commands appear on the TV when they are ready. Scene 1 does not need a model at all: the handler can queue the `appear` commands straight away for the fastest response. (Piece 2.)

## Passing the TV the pieces it needs

- `ghost` with `asks: true` means the ghost is waiting for the presenter. The TV can show a "listening" cue until the next command.
- Lines play in order, one at a time: the TV queues each `talk` and starts the next when the audio ends (the rules are in `docs/ws-contract.md`). (Pieces 4 and 5.)
- The message format is locked in `docs/ws-contract.md`, with samples in `contracts/ws/`.

## The conductor script

```bash
# 1. No AWS needed. Checks the conductor itself against a fake API (also runs in `make test`).
python scripts/ghost_conductor.py selftest

# 2. TV pieces: queue scripted commands to a test device, with no agent. Print only:
python scripts/ghost_conductor.py puppet --dry-run
python scripts/ghost_conductor.py puppet --table <TableName> --device firetv-2

# 3. Full rehearsal against the real stack: posts each presenter line like the Bee does,
#    watches the timeline, and prints PASS, WARN or FAIL for each check.
python scripts/ghost_conductor.py live --api <ApiUrl> --step
python scripts/ghost_conductor.py live --api <ApiUrl> --scene question --line "Ghosts, what is for lunch?"
```

`live` posts to the real API and the agent's commands go to the real device id (`firetv-1` by default), so run it with the team's agreement, and use `--device` to test a different TV. `puppet` queues commands into the shared DynamoDB table: use a test device id such as `firetv-2`.

What it cannot check: whether the jokes are funny. Read the printed lines yourself.
