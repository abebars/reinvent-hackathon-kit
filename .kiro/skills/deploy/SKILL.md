---
name: deploy
description: Build, test and deploy the whole stack to AWS with the AgentCore CLI, then print the URLs. Use when asked to deploy, ship, redeploy or update the cloud.
---

# Deploy

Run from the repo root.

1. `make test` must pass. If it fails, stop and fix it first.
2. `cd agentcore/cdk && npm run build && cd ../..` to catch TypeScript errors before deploying.
3. `agentcore deploy` (add `--target <name>` if not default). First deploy in an account bootstraps CDK; that's expected.
4. `agentcore status` and read the stack outputs: `ApiUrl`, `DashboardUrl`, `AgentRuntimeArn`.
5. Smoke test: `make smoke API=<ApiUrl>`.
6. Tell the user the dashboard URL and post a one-line note in `docs/changelog.md` (time + what changed).

If deploy fails: read the CloudFormation event that failed first (`agentcore logs` / console), fix the cause, redeploy. Never delete the stack to "start clean" without a human saying so.
