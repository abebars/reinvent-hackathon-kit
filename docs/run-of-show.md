# Run of show: game day, 12:00 to 4:00 pm PT

> Today's schedule (Ghost Channels). Build ends 4:00 pm PT, judging at 5:00, winners at 5:30. The checkpoints and the freeze come from `.kiro/steering/product.md` and `docs/work-split.md`. If those change, change this table too.

Screens are livestreamed the whole time. Every block below has an end time and a "done when". If a block runs late, cut scope. Never cut the freeze or the rehearsal.

Before you touch a laptop, read `docs/on-camera.md`.

| Time (PT) | Block | Who | Done when |
|---|---|---|---|
| 12:00 to 12:15 | Kickoff (done) | Everyone | Ghost Channels picked, prompt and criteria in `product.md` |
| 12:15 to 1:15 | Walking skeleton, and test the Bee link | Everyone, in their own folders | A question reaches the agent and a ghost card shows on the TV. Ugly is fine. The Bee-to-API lag is timed |
| 1:15 | **Bee go/no-go** | Device | Bee lag under about 15 seconds: the Bee is the main path. Over that: the typed or Nova Sonic question page is the main path and the Bee becomes a stretch beat |
| 1:15 to 2:15 | Build steps 1 to 3 of the one flow | Agent, device, infra | Summon, a judge's question and the interruption work |
| 2:15 | **Checkpoint** | Everyone, 5 min | Summon, judge question and interruption run end to end, from the wake phrase to the ghost's card and voice on the TV. If not, cut to the fallback page and keep going |
| 2:15 to 3:15 | Build the possession beat and the close | Agent, device, infra. Story writes | The Policy DENY then ALLOW runs on screen, the close card exists, and one full run happens with all five watching. Exact demo inputs are in `demo-script.md` |
| 3:05 | Last feature deploy starts | Deploy owner | A deploy takes 5 to 7 minutes plus `make smoke`, so it lands before the freeze |
| 3:15 | **Feature freeze** | Everyone | Nothing new after this. Only fixes on the demo path. New ideas go in `docs/later.md` |
| 3:15 to 3:35 | Rehearse twice, timed | Everyone | Two clean runs, both under 3 minutes, with the fallback line practiced once |
| 3:35 to 3:45 | Record the backup video | Story and device | `docs/backup.mp4` exists, 60 to 90 seconds, dashboard visible, no secrets on screen |
| 3:45 | **Submit** | Representative | Submitted with the repo link, demo link and text. Don't wait for 4:00 |
| 3:45 to 4:00 | Buffer | Everyone | Re-run `make smoke`, close every tab and terminal that isn't part of the demo, and charge the devices |
| 4:00 | Build ends | | |
| 5:00 | Judging | Everyone | |
| 5:30 | Winners | | |

## Rules that protect the 4 hours

- **One flow.** If it isn't in the one flow in `product.md`, it doesn't get built.
- **Deploy early, deploy small.** Only the deploy owner runs `make deploy`, from an up-to-date `main`. Only deploy changed code, and never deploy after 3:30, so there's time to fix one bad deploy before 4:00.
- **Every 30 minutes**, the story owner asks one question out loud: "Does the one flow still work?" If no, everyone stops feature work until it does.
- **Stuck for 10 minutes?** Say it out loud and swap to the fallback. The Bee has the typed or Nova Sonic question page, the TV has `tv.html` in the Silk browser, Policy has the cached denial from rehearsal, and the demo has the backup video.
- **Commit small and often**, each person from their own laptop, under their own name. Judges verify each member's role from the history.

## Roles for a team of 5

| Seat | Kiro agent | Owns |
|---|---|---|
| Agent and AWS | `agent-builder` | `app/` |
| Device | `device` | `devices/`, `services/` |
| Infra and dashboard | `infra` | `agentcore/`, `web/` |
| Story and pitch (also the Representative) | `story` | `docs/`, README, submission |
| Floater (fifth person) | whichever agent fits | Pairs on the riskiest piece at each checkpoint, then owns the backup video and rehearsal timing |
