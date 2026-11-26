# Running Kiro as a team of 5

How five people on five laptops share one brain for 4 hours. Checked against the Kiro docs as of Nov 2026.

## The one idea

Kiro has no shared team workspace. **Git is the team brain.** Anything committed under `.kiro/` and `AGENTS.md` loads on every laptop after a `git pull`, and anything else stays on one laptop.

| Layer | Where it lives | Shared? | What we use it for |
|---|---|---|---|
| Steering | `.kiro/steering/*.md` | Yes, via git | Product, tech rules, per-device playbooks, **team memory** |
| Team memory | `.kiro/steering/team-memory.md` | Yes, via git | Decisions, gotchas, facts, dead ends. Added with the `remember` skill |
| Skills | `.kiro/skills/<name>/SKILL.md` | Yes, via git | Repeatable procedures: kickoff, deploy, add a tool, remember |
| Role agents | `.kiro/agents/*.md` | Yes, via git | One per seat, scoped to its folders, with deny rules |
| Hooks | `.kiro/hooks/*.json` | Yes, via git | Sync check, lint, tests, secrets scan, changelog |
| Specs | `.kiro/specs/<flow>/` | Yes, via git | The one flow, with tasks tagged by role |
| MCP servers | `.kiro/settings/mcp.json` | Yes, via git | AWS, AgentCore, Strands docs, IaC |
| Kiro memory | Each laptop, per user | **No** | Personal habits only. It is off by default |
| Powers | Installed per user | **No** | Each person installs them (`make addons`) |
| Credentials | `~/.aws`, `.env.local` | **Never** | Off camera, never committed |

## Memory: personal vs team

- **Kiro's built-in memory** (IDE 1.4+, CLI 2.29+) is stored locally per user and is off by default. It can't be shared through the repo. Set it to "Use and create when asked" so it never surprises you on camera. Use it for personal habits only.
- **Team memory** is `.kiro/steering/team-memory.md`. It's always loaded, so every agent on every laptop sees it. Say "remember that the Echo needs the skill re-enabled after deploy" and the `remember` skill appends a dated line, commits and pushes it.
- **No merge fights:** `.gitattributes` marks the team memory and `docs/changelog.md` as `merge=union`, so five people appending at once keep every line.
- **Staying current:** a SessionStart hook fetches and tells you if your laptop is behind. Pull before you start a new task.

## Per-laptop setup (Saturday night, about 10 minutes, on top of `make doctor`)

1. Open the repo in Kiro and **trust the workspace**. Workspace agents and hooks don't load until you do.
2. Settings: set Memory to "Use and create when asked" and the model to Auto (saves credits).
3. Pick your seat's role agent (`agent-builder`, `device`, `infra`, `story`) in the agent picker, or `kiro-cli --agent <name>`.
4. Run `make addons` for the vetted third-party skills and powers. They're per user, not in git.
5. Ask your agent "what do you know about today?" It should quote `product.md` and the team memory. If it doesn't, the workspace isn't trusted.

## Team rhythm on the day

- **Pull often.** Pull before every new task, and whenever the sync hook says you're behind.
- **Commit small and push.** Your teammates' agents only learn from what's pushed.
- **Remember out loud.** Anyone who hits a gotcha or makes a decision says "remember ..." to their agent.
- **One spec, tagged tasks.** The kickoff skill writes `.kiro/specs/<flow>/tasks.md` with `[agent]`, `[device]`, `[infra]` and `[story]` tags. Each person runs only their tagged tasks.
- **Folders are lanes.** Role agents can write freely only in their own folders and must ask outside them. That's what keeps five agents from editing the same file.

## IDE vs CLI gotchas

- Some hook triggers are **CLI V3 only**: file create, save and delete, plus pre and post task execution. In the IDE, the lint-on-save and tests-after-task hooks won't fire, so run `make lint test` by hand or use the CLI.
- Custom agents in the IDE and CLI both work from `.kiro/agents/*.md`. Ours list steering and skills in `resources` explicitly, because the docs disagree on whether agents inherit them.
- Every hook with an agent action starts a new agent loop and costs credits. The changelog hook is the only one we run per turn.

## Videos worth 30 minutes before Sunday (kiro.dev/videos)

- [Kiro subagents explained](https://kiro.dev/videos/swJpPNMc65s/) (Apr 2026): how role agents and subagents split work.
- [Build with Custom AI Agents in Terminal, Kiro CLI full demo](https://kiro.dev/videos/HI_qexVlU2Y/) (Nov 2025): custom agents end to end.
- [Introducing Kiro Agent Hooks](https://kiro.dev/videos/RhctEnCfysY/) (Jul 2025): hooks basics.
- [Kiro Powers: Empower your AI agents](https://kiro.dev/videos/M46PSAXpMfA/) (Dec 2025): what powers are and when to use them.
- [How granular should your specs be?](https://kiro.dev/videos/4TBKvkG-WwA/) (Aug 2025): sizing the one-flow spec.
- [Build production-ready AI agents with AgentCore and Kiro](https://kiro.dev/videos/dBhdowXEniw/) (Dec 2025): our exact stack.
- [How two devs used Kiro to win a robotics hackathon](https://kiro.dev/videos/yTVWICb6ZI4/) (May 2026): a hackathon story.

## Docs

[Steering](https://kiro.dev/docs/steering/) · [Skills](https://kiro.dev/docs/skills/) · [Custom agents](https://kiro.dev/docs/custom-agents/) · [Hooks](https://kiro.dev/docs/hooks/) · [Powers](https://kiro.dev/docs/powers/installation/) · [Memory](https://kiro.dev/docs/memory/)
