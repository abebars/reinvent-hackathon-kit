# Run of show: 4 hours, 12:00 to 4:00 pm PT

> Check the times at check-in. AWS's public page (Builder Center, Nov 2026) says hacking runs 12:30 to 4:15 pm PT, judging at 5:00 and winners at 5:30. If that holds, shift every block below by 30 minutes and keep the same lengths.

Build time is 4 hours, and screens are livestreamed the whole time. Every block below has an end time and a "done when". If a block runs late, cut scope. Never cut the freeze or the rehearsal.

Before you touch a laptop, read `docs/on-camera.md`.

| Time (PT) | Block | Who | Done when |
|---|---|---|---|
| Sat, after the 5:30 Meet & Greet (teams are assigned there) | Laptop prep, stack deployed, roles picked | Everyone | `make doctor` is all green on every laptop, and `make smoke` passes against the team stack |
| 12:00 to 12:15 | Kickoff | Story leads, everyone joins | Prompt and criteria are pasted into `product.md`, one idea is picked, roles are in `TEAM.md`, and the spec tasks exist |
| 12:15 to 1:15 | Walking skeleton | Everyone, in their own folders | A judge-style input on the real device reaches the agent, and the agent visibly does something back. Ugly is fine |
| 1:15 | Checkpoint 1 | Everyone, 5 min | The skeleton works. If not, drop to the simplest device path (HTTP adapter on a laptop) and keep going |
| 1:15 to 2:30 | Build the one flow | Agent, device, infra | The 4 steps in `product.md` run end to end, twice in a row |
| 2:30 | **Feature freeze** | Everyone | Nothing new after this. Only fixes on the demo path. New ideas go in `docs/later.md` |
| 2:30 to 2:45 | Record the backup video | Story and device | `docs/backup.mp4` exists, 60 to 90 seconds, dashboard visible, no secrets on screen |
| 2:45 to 3:15 | Harden and write | Agent and infra harden. Story writes | Exact demo inputs are in `demo-script.md`, the submission text is drafted, and the README shows what we built |
| 3:15 to 3:45 | Rehearse twice, timed | Everyone | Two clean runs, both under 3 minutes, with the fallback line practiced once |
| 3:45 | **Submit** | Representative | Submitted with the repo link, demo link and text. Don't wait for 4:00 |
| 3:45 to 4:00 | Buffer | Everyone | Re-run `make smoke`, close every tab and terminal that isn't part of the demo, and charge the device |

## Rules that protect the 4 hours

- **One flow.** If it isn't in the 4 steps in `product.md`, it doesn't get built.
- **Deploy early, deploy small.** The first `agentcore deploy` of the day is the night-before one. On game day, only deploy changed code (`agentcore deploy`), and never deploy after 3:30.
- **Every 30 minutes**, the story owner asks one question out loud: "Does the one flow still work?" If no, everyone stops feature work until it does.
- **Stuck for 10 minutes?** Say it out loud and swap to the fallback. The device has `#device-unknown`, the agent has a hard-coded reply, and the demo has the backup video.
- **Commit small and often**, each person from their own laptop, under their own name. Judges verify each member's role from the history.

## Roles for a team of 5

| Seat | Kiro agent | Owns |
|---|---|---|
| Agent and AWS | `agent-builder` | `app/` |
| Device | `device` | `devices/`, `services/` |
| Infra and dashboard | `infra` | `agentcore/`, `web/` |
| Story and pitch (also the Representative) | `story` | `docs/`, README, submission |
| Floater (fifth person) | whichever agent fits | Pairs on the riskiest piece at each checkpoint, then owns the backup video and rehearsal timing |
