---
name: submission-pack
description: Produce the hackathon submission - README polish, description text, prior-work list, team roles, screenshots checklist and video script. Use at the feature freeze or when asked to prepare the submission.
---

# Submission pack

1. README: problem, one-sentence pitch, demo GIF/screenshot slots, how it works (link `docs/architecture.md`), AWS services and why, how to run, team and roles. Use the judging criteria's exact words from `product.md`.
2. `docs/submission.md`: the description text for the form (short and long versions), the demo link, the repo link, the video link.
3. `PRIOR_WORK.md`: list everything that existed before game day (this starter kit at tag `kit-v1`, the AgentCore CLI template, third-party skills/powers/MCP servers and their licenses) and how we significantly changed it. Get the diff with `git diff --stat kit-v1..HEAD`.
4. `TEAM.md`: each member, role, and what they built, matched to `git shortlog -sn kit-v1..HEAD`.
5. `docs/demo-script.md`: final 3-minute script and the 60-90 s backup video script.
6. Run the `secrets-check` skill. Then remind the humans to make the repo public and submit early.
