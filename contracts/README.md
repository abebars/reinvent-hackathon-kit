# Contracts

One sample JSON per message that crosses a piece boundary. See `docs/work-split.md`.

- Piece 3 (agent) tests that the commands it sends match the `command-*.json` samples.
- Pieces 4 and 5 (TV) feed the `command-*.json` samples into their tests.
- Pieces 1 and 2 use `bee-event.json`, `ask-fallback.json` and `event-remote-press.json`.

- `emotions.json` is the shared emotion list: the agent picks one per ghost reply, and the TV draws it. Piece 5 owns that file. The ghosts' personalities are in `app/agent/ghosts/`.

Piece 2 owns this folder (except `emotions.json`). To change a message shape, edit the sample in a small pull request and tell everyone. The example names, ids, timestamps and URLs here are placeholders.
