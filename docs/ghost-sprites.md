# Which sprite shows which emotion

The art is in PR #14 (`web/dashboard/ghosts/`). Each ghost has a base picture plus expression sprites. The agent sends an **emotion** (one of `contracts/emotions.json`) with every line, and the TV picks the sprite. This is a starting map. Piece 5 owns the look and can tune it.

## Rules

- **Idle:** the base picture (`<id>.png`), blinking with `<id>-blink.png` every few seconds.
- **Talking:** switch between `<id>-talk1.png` and `<id>-talk2.png` about every 150 ms while the line plays, and show the emotion sprite for the first moment and between words if you like.
- **Emotion:** use the table. A ghost is only ever sent one of its own allowed emotions. If a sprite is missing, use the base picture.
- **The colour, motion and face** from `contracts/emotions.json` still apply on top of the sprite.

## The map

| Emotion | `boo-launch` | `lagatha` | `ghary` |
|---|---|---|---|
| neutral | base | base | base |
| delighted | `hype` | not used | `win` |
| smug | `win` | `win` | not used |
| indignant | `angry` | `angry` | `angry` |
| sulking | `sulk` (or `deprecated` if he was called old) | `sulk` | not used |
| flustered | `shock` | `shock` | `shock` |
| weary | not used | `watch` | `temples` |
| scheming | not used | not used | `stamp` |

Special sprites to use for moments in the demo:

- **`lagatha-merged`:** her three out-of-sync copies join up when she finally catches up with a joke.
- **`ghary-stamp`:** show it behind the `policy` card, stamping DENIED or APPROVED.
- **`boo-launch-deprecated`:** a gag when anyone calls him old or legacy.

## Check

The ghosts and their allowed emotions are in `app/agent/ghosts/ghosts.json`. A test checks that every allowed emotion is in the shared list. Sprite file names come from PR #14.
