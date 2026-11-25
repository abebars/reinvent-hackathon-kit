# AGENTS.md

Hackathon starter kit: a Strands agent on Amazon Bedrock AgentCore that talks to any Amazon device through an adapter layer. Built to be driven from Kiro.

- Read `.kiro/steering/product.md` first: it holds today's prompt, judging criteria and the one flow we demo.
- Stack and rules: `.kiro/steering/tech.md`. Layout and data contracts: `.kiro/steering/structure.md`.
- Test: `make test`. Lint: `make lint`. Deploy: `agentcore deploy` (see the `deploy` skill). Smoke: `make smoke API=<ApiUrl>`.
- This repo goes public: never commit secrets, certs, `.env*` files or account ids. Run `make secrets` before pushing.
- Small commits, clear messages, `make test` green before every commit.
