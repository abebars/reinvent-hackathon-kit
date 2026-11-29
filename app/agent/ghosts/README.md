# The ghosts

Three original characters. None is based on a real person. Each has a character file here (`gossip.md`, `magician.md`, `manager.md`) and an entry in `ghosts.json`.

## How the pieces use this

- **The agent (piece 3)** loads `ghosts.json` and the character files. The router picks the ghost that fits the question, and the reply is written in that ghost's voice from its file.
- **The TV (piece 5)** never reads these files. It gets everything it needs in the `ghost` command: `ghostId`, `name`, `imageUrl`, `emotion`, `text`. It draws the emotion from `contracts/emotions.json`.
- **Polly** uses the `voice` entry for that ghost.

## What the agent must return

For each reply, one JSON object and nothing else:

```json
{ "ghostId": "gossip", "emotion": "indignant", "text": "Two hundred years I have watched this house..." }
```

- `ghostId` is one of the ids in `ghosts.json`.
- `emotion` must be in that ghost's `allowedEmotions`. If it is not, use `defaultEmotion`.
- `text` is 25 words or fewer, so the card and the voice stay in sync.

The agent sends this as a `ghost` command and a `speak` command (see `docs/work-split.md`).

## Rules for every ghost

- Stay in character, in the voice and with the history in the character file. Do not contradict it.
- Never claim to be a real person, and never mock a real person by name. Real quotes from teammates or judges come only through the checked "quote" feature, with their consent.
- Keep it light and clean. Death is a joke about paperwork and grudges, never about harm.
- Use what the ghost remembers (grudges, who said what) so the answers stay consistent through the demo.
- Interruptions: when a second ghost is in the room, it may cut in with one line from its "Interrupts" list.

## To add or change a ghost

Edit its character file, `ghosts.json`, and its art together. Run `make test`: the tests check every ghost has a file and uses only emotions from the shared vocabulary.
