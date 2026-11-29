# The ghosts

**Three ghosts are defined:** Boo-Launch (`boo-launch`), Lagatha (`lagatha`) and Ghary (`ghary`), matching the art and brief in PR #14. This folder is also the framework for adding or changing a ghost. Every ghost is an original character, never a real person.

## How the pieces use this

- **The agent (piece 3)** loads `ghosts.json` and each ghost's character file. The router picks the ghost that fits the question, and the reply is written in that ghost's voice from its file. Build and test the router against the registry so it works with whatever ghosts are added. Tests use a fake ghost.
- **The TV (piece 5)** never reads these files. It gets everything in the `ghost` command: `ghostId`, `name`, `imageUrl`, `emotion`, `text`. It draws the emotion from `contracts/emotions.json`.
- **Polly** uses the ghost's `voice` entry.
- **`context.md`** is the stage setting shared by every ghost (AWS re:Invent, the audience, how to joke about AWS services). Add it to every ghost's system prompt, after the character file.

## What the agent must return

For each reply, one JSON object and nothing else:

```json
{ "ghostId": "example-ghost", "emotion": "smug", "text": "A short line in the ghost's voice." }
```

- `ghostId` is one of the ids in `ghosts.json`.
- `emotion` must be in that ghost's `allowedEmotions`. If it is not, use `defaultEmotion`.
- `text` is 25 words or fewer, so the card and the voice stay in sync.

The agent sends this as a `ghost` `talk` message, with the Polly voice in `audioUrl` (see `docs/ws-contract.md`).

## To add a ghost

1. Copy `_template.md` to `<id>.md` and fill it in: life and death, unfinished business, personality and voice, emotions, relationships, what they know, example and interrupt lines.
2. Add an entry to `ghosts.json`:

```json
{
  "id": "example-ghost",
  "name": "Full Name",
  "title": "Short title",
  "imageUrl": "/ghosts/example-ghost.png",
  "voice": { "provider": "polly", "voiceId": "<a Polly voice>", "engine": "neural" },
  "defaultEmotion": "neutral",
  "allowedEmotions": ["neutral", "smug"]
}
```

3. Add the art as `web/dashboard/ghosts/<id>.png`. One image per ghost is enough: the emotion changes the colour, motion and face, not the picture.
4. Run `make test`. The tests check each ghost has a character file and uses only emotions from the shared list.

Check the Polly voice in the Polly console before relying on it.

## Rules for every ghost

- Stay in character, with the voice and history in the character file. Do not contradict it.
- Never claim to be a real person, and never mock a real person by name. Real quotes from teammates or judges come only through the checked "quote" feature, with their consent.
- Keep it light and clean. Death is a joke about paperwork and grudges, never about harm.
- Use what the ghost remembers (grudges, who said what) so answers stay consistent through the demo.
- When a second ghost is in the room, it may cut in with one line from its "Interrupts" list.
