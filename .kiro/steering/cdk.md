---
inclusion: fileMatch
fileMatchPattern: ["agentcore/cdk/**/*.ts", "agentcore/*.json"]
---

# CDK and AgentCore project conventions

- Runtimes, memories, gateways and policies are declared in `agentcore/agentcore.json` and added with `agentcore add ...`. Don't hand-build them in CDK.
- Everything else goes in `agentcore/cdk/lib/cdk-stack.ts`, below the `AgentCoreApplication`.
- Wire resources to the agent with `this.application.runtime('agent')`: `grantRead/grantWrite/grantReadWrite`, `grant(actions, resources)`, `addEnvironmentVariable`.
- Hackathon resources use `RemovalPolicy.DESTROY` so teardown is clean.
- Add a `CfnOutput` for anything a human or device needs (URLs, ARNs).
- Check with `npm run build` in `agentcore/cdk/`, deploy with `agentcore deploy` from the repo root.
