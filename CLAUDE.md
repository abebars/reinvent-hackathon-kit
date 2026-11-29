# CLAUDE.md

Claude Code reads the same team brain as Kiro. `.kiro/` stays the single source of truth: edit the files there, never copies of them.

@AGENTS.md

## Always loaded (Kiro "always" steering)

@.kiro/steering/product.md
@.kiro/steering/tech.md
@.kiro/steering/structure.md
@.kiro/steering/team-memory.md
@.kiro/steering/device-firetv.md

## Loaded by path (`.claude/rules/`)

- Python under `app/` → `.kiro/steering/strands-agent.md`
- CDK and `agentcore/*.json` → `.kiro/steering/cdk.md`

## Read when relevant (Kiro "manual" and "auto" steering)

When a skill or doc says `#device-alexa`, `#device-firetv`, `#device-iot`, `#device-unknown` or `#pitch`, read `.kiro/steering/<name>.md`.
- The device is Fire TV on Vega OS (always loaded above). The other `device-*.md` files are only for a change of device.
- Writing anything judges read, watch or hear → `pitch.md`.

## Reading Kiro instructions in Claude Code

- Skills live in `.kiro/skills/` and are linked into `.claude/skills/`, so `/game-day-kickoff`, `/remember`, `/deploy` and the rest work here.
- "Role agent name" or "your role" = your seat in `TEAM.md` (`agent-builder`, `device`, `infra`, `story`). Ask once if `TEAM.md` doesn't say.
- "Quick Spec" = a folder `.kiro/specs/<flow>/` with `requirements.md`, `design.md` and `tasks.md`, shaped like `.kiro/specs/starter-kit/`. Tag each task `[agent]`, `[device]`, `[infra]` or `[story]`, and only work the tasks tagged for your seat.
- "Kiro memory" (personal) = your own Claude Code memory. Team facts always go to `team-memory.md` with `/remember`.
- Role subagents with the same names live in `.claude/agents/`. Stay in your seat's folders (see "Game-day roles" in `README.md`); ask before editing outside them.

## AgentCore and Strands: official docs only

Before answering a question about AgentCore or Strands, or writing code that uses them, look it up in the official docs through the MCP servers in `.mcp.json`: `agentcore` (`search_agentcore_docs`, `fetch_agentcore_doc`) and `strands` (`search_docs`, `fetch_doc`). Don't rely on remembered APIs, versions or config fields. Cite the pages you used, and say so when the docs don't cover something.

## Habits Kiro enforced with hooks

- After finishing a spec task, run `make test` and keep it green before moving on.
- After a turn in which you changed code, append one line to `docs/changelog.md`: local time, your role, what changed in plain words.
- Lint and a secrets scan run automatically on every file you edit (`.claude/hooks/post_edit.sh`). If it reports a secret, remove it before doing anything else.
- Pull `main` often (`git pull --rebase --autostash`): before every task, branch, deploy and PR, and again when a task runs long. Five people merge every few minutes. The session-start hook says when this laptop is behind.
