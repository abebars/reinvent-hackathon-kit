# Team access to the AWS account

Everyone works in one AWS account, **276313926502**, in one region, **us-east-1**, as full admin (the `hackathon-team` group). There are no access keys: you sign in with a browser and the CLI gets short-lived credentials. Do all of this **off camera**.

The team lead gives you, privately (not in chat that's on screen): your username (your first name in lowercase: `john`, `dipali`, `lyndon` or `ahmed`) and a temporary password.

## 1. Console, once

1. Open `https://276313926502.signin.aws.amazon.com/console` and sign in with your username.
2. Set a new password when asked.
3. Top right, your name, **Security credentials**, **Assign MFA device**. Use an authenticator app.
4. Top right, region picker: choose **US East (N. Virginia) us-east-1**. Our stack is only there.

## 2. CLI (AWS CLI v2.32 or newer: `aws --version`)

You need **one profile, named `hackathon`**. `aws login` creates it for you:

```bash
aws login --profile hackathon --region us-east-1   # opens the browser, sign in with your username
```

Then in the repo:

```bash
cp .env.example .env.local    # already has AWS_PROFILE=hackathon and AWS_REGION=us-east-1
make doctor                   # must say "signed in to account ****6502" and "Bedrock model ... answers"
```

When the login expires (`make doctor` says "not signed in"), run the same `aws login --profile hackathon --region us-east-1` again.

Don't create any other profile, role profile or access key. If an older note told you to set up `hack-login` plus a separate `hackathon` profile with `role_arn`, ignore it: your user has admin directly, so a role switch isn't needed.

## 3. Rules

- **Only the infra owner runs `make deploy`**, after `git pull`. Everyone deploys to the same stack, `AgentCore-hackkit-default`, so a deploy from a laptop that's missing a teammate's pushed work rolls that work back. Everyone else tests locally with `agentcore dev` and pushes.
- You are full admin, and the account has other stacks. Only touch `AgentCore-hackkit-*` and the CDK bootstrap stack in us-east-1. Never delete a stack without the team lead saying so.
- Never create access keys.

## After the event (team lead)

```bash
scripts/team_access.sh delete john dipali lyndon ahmed
rm .env.team-passwords
```

This removes the users, the group, the role and the local password file.
