---
name: remember
description: Save something the whole team should know to the shared team memory. Use when someone says "remember", "note that", "we decided", "don't try X again", or when a bug fix, decision, device detail or dead end comes up that another teammate would otherwise rediscover.
---

# Remember (shared team memory)

1. Pick the section of `.kiro/steering/team-memory.md`: Decisions, Gotchas, Facts or Ruled out.
2. Append ONE line at the end of that section: `- HH:MM <role>: <the fact, under 25 words>`. Use the local time and your role agent name.
3. Never include secrets, keys, account IDs, tokenized URLs or personal data. If the fact needs one, write where to find it instead ("API URL: `agentcore status`").
4. Never rewrite or delete another line. To correct one, strike it through (`~~old~~`) and append the new line.
5. Commit only that file and push, so the team gets it now:
   `git add .kiro/steering/team-memory.md && git commit -m "Team memory: <short>" && git pull --rebase -q && git push -q`
6. Say in one sentence what you saved.

Personal preferences (your editor, your shortcuts) go in your own Kiro memory, not here.
