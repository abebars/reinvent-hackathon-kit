# Ghost Channels: team brief (12:55 PT)

## The idea in one breath
Our Fire TV is haunted. Three funny ghosts live in it. They **overheard everything we said today** (through the Bee), they argue with each other on the TV, and they **fight the judge for the remote**. At the end they sign a "Tenancy Agreement for the Afterlife" with the judge's rulings as house rules.

## Meet the ghosts
| Ghost | Who they are | Catchphrase | Colours |
|---|---|---|---|
| **Boo-Launch** 📣 | Announces everything like a product launch. Body made of toy bricks | "Now generally available: your problems!" | Orange `#FF9900`, white |
| **Lagatha** ⏳ | Victorian lady, always right, always late. Quotes things we said hours ago | "I was right. Eventually." | Violet `#6B4EFF`, silver |
| **Ghary** 📋 | Middle manager of the afterlife. Forms, stamps, meetings | "Let's take this offline. Permanently." | Beige `#D9CBB0`, fluorescent green |

All ghosts glow mint green (`#7CFFB2`) on a dark background (`#0B1410`).

**Images (v1, refine later):** `web/dashboard/ghosts/boo-launch.png`, `ghary.png`, `lagatha.png`. 640 px, transparent PNG, about 500 KB each. Use them in `tv.html` as `ghosts/<name>.png`. To replace one, keep the same file name and size.

## How it works (no magic)
```
Bee (worn by us) → Bee iPhone app → Bee cloud → laptop (bee stream) → our API → DynamoDB
                                                                         ↓
Fire TV (tv.html or Vega app)  ←── polls every 1 s ──  ghost agents on Bedrock
Fire TV remote presses ──→ our API
```
- The **Bee and the Fire TV never talk to each other.** A laptop passes the Bee's lines to our API.
- The Bee is the ghosts' **ears**: they quote what we said earlier ("At 1:40 you promised to clean the fridge"). Bee's delay doesn't matter.
- The **remote** is the live input. It's instant.

## The 3-minute demo
1. A judge picks two ghosts with the remote.
2. The ghosts argue on the TV, and one quotes something our team really said today (from the Bee).
3. The judge tries to pick a side, and the ghosts drag the cursor toward their own answer.
4. The judge rules. The loser sulks, and the agreement card appears.
5. Reveal: the dashboard shows the Bee lines and the agent's trace. "Two Amazon devices, one haunted house."

## Who does what
| Seat | Job |
|---|---|
| **Device (Bee)** | `bee login --qr`, then a small script: `bee stream` → `POST /events`. Get consent from all five of us first |
| **Agent** | The three ghost personas, grudges in Memory, new TV verbs (`push`, `flicker`) |
| **TV / UI** | Ghost cards and haunted theme in `web/dashboard/tv.html` (same screen as the Fire TV app). Ghost images go in `web/dashboard/ghosts/` |
| **Infra** | One stack, one region (us-east-1). Merge `avinash/kit-fixes` first. Only this person deploys |
| **Story** | Pitch, demo script, backup video, consent notice |

## What to install / set up
- **Bee:** iPhone with the Bee app in Developer Mode (tap the version number 5 times in Settings). CLI: `npm i -g @beeai/cli@0.9.0`, then `bee login --qr`.
- **Fire TV, fast path:** nothing. Open `web/dashboard/tv.html?api=<ApiUrl>&device=firetv-2` in a browser, then in the Fire TV's Silk browser.
- **Fire TV, native app (later):** Vega SDK on a Mac, 30-60 min. Only after the 2:00 checkpoint.

## Rules
- **Consent first.** All five agree to the Bee recording. Tell the teams next to us. No outsiders' names on screen.
- **One stack.** Don't deploy from your laptop unless you're the infra owner.
- **No text inside images.** Add all text in code (24 px or bigger) so it's sharp and editable.
- **No real people as ghosts.** The ghosts are original characters.

## Making the ghost images (ChatGPT)
Send this first, then one message per ghost in the same chat so the style matches:
```
I'm designing cartoon ghost characters for a funny Fire TV game. Use one style for every image in this chat:
friendly slightly spooky cartoon, bold outlines, soft cel shading, semi-transparent ghosts with a mint-green
glow (#7CFFB2), readable from far away on a big TV. No text, no logos, no real people, no brand names.
Full body, centered, square 1:1, transparent background. Reply "ready".
```
- **Boo-Launch:** over-excited ghost made of chunky generic toy bricks, holding a megaphone, party hat, confetti, arms wide "ta-da", orange `#FF9900` and white.
- **Lagatha:** elegant Victorian lady ghost, lace collar, tall bun, slow pocket watch, shown as three slightly out-of-sync copies, a spinning loading ring as her halo, smug, violet `#6B4EFF` and silver.
- **Ghary:** tired office-manager ghost, rumpled shirt and tie, lanyard, clipboard and coffee mug, flickering fluorescent light above him, beige `#D9CBB0` and grey with a fluorescent green accent.

## Timeline
- **12:55-1:15** Consent, `bee login`, ghost images, `tv.html` open on a laptop.
- **1:15-2:00** One ghost talks on the TV and quotes one real Bee line.
- **2:00 checkpoint** Two ghosts arguing plus the cursor fight. If not, keep one ghost and cut the fight.
- **2:00-3:15** Polish, voices, the agreement card, Fire TV native app if there's time.
- **3:15 freeze.** Rehearse twice, record the backup video, submit.
