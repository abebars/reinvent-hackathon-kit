---
name: game-day-kickoff
description: Turn the surprise hackathon prompt and judging criteria into our plan. Use at the start of game day, when someone pastes the prompt or criteria, or asks "what should we build".
---

# Game-day kickoff

Input: the prompt and judging criteria (pasted by the user), and what we know about the device.

1. Paste the prompt and the criteria VERBATIM into `.kiro/steering/product.md`.
2. Propose 3 ideas, each mapped to one pattern: ambient helper, voice concierge, shared screen, physical trigger, guardian. For each give: the person, the one flow (4 steps), the wow moment, why the device can't be removed, AWS services used, risk.
3. Score each 1-5 on: fit to the criteria's exact words, device is essential, buildable by the 2:30 feature freeze (about 2 hours of build), wow. Recommend one. The humans decide.
4. After they pick: fill in the pitch, the one flow, the device and the out-of-scope list in `product.md`.
5. Update `MISSION` in `app/agent/prompts.py` to match.
6. Create a Quick Spec for the one flow under `.kiro/specs/<flow-name>/` with tasks tagged by role: [agent], [device], [infra], [story].

Keep it under 15 minutes: the team should be building by 12:15. Don't write feature code in this skill.
