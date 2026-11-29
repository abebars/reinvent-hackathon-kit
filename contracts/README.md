# Contracts

Sample JSON for the messages that cross a piece boundary. See `docs/work-split.md`.

## Agent to Fire TV (locked): `ws/` and `ws-message.schema.json`

The ghost protocol, version 1. The spec is `docs/ws-contract.md`.

- `ws/*.json`: one valid sample message for each action (`ghost` appear, talk, idle and leave, `theme`, `nudge_cursor`, `flicker`, `policy`, `clear`).
- `ws-message.schema.json`: the structure as a JSON Schema.
- Python: `app/agent/contract.py` builds and validates messages. TypeScript: `devices/vega/app/src/protocol.ts` parses them. Both are tested against these samples, so they cannot drift.
- To change the protocol, open a small PR that edits the spec, the schema and the samples together, and tell the owners of pieces 3, 4 and 5.

## Into the API

Every endpoint, with its rules and responses: `docs/api.md`.

- `bee-event.json`: what the Bee command-line tool posts to `POST /events`.
- `ask-fallback.json`: the typed or voice fallback page posting the same thing.
- `event-remote-press.json`: the TV reporting a remote key press to `POST /events`.

## Shared

- `emotions.json`: the emotion list with an accent colour, motion and face for each. The agent picks one per ghost line, and the TV draws it. Piece 5 owns this file.

The example names, ids, timestamps and URLs here are placeholders. The ghosts' personalities are in `app/agent/ghosts/`.
