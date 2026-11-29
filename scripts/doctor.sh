#!/usr/bin/env bash
# Laptop preflight for game day. Safe to run on camera: prints no secrets and masks the account id.
# Usage: make doctor   (reads AWS_PROFILE / AWS_REGION / MODEL_ID from .env.local if present)
# Sign in with `aws login` (AWS CLI 2.32.0+). Every failed check prints the command that fixes it.
set -uo pipefail
cd "$(dirname "$0")/.."

if [[ -f .env.local ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env.local >/dev/null 2>&1
  set +a
fi

fails=0
fixes=()  # one entry per failed/warned check: "what|command"
ok()   { printf '  \033[32mok\033[0m    %s\n' "$1"; }
warn() { printf '  \033[33mwarn\033[0m  %s\n' "$1"; [[ -n "${2:-}" ]] && fixes+=("$1|$2"); return 0; }
bad()  { printf '  \033[31mFAIL\033[0m  %s\n' "$1"; fails=$((fails + 1)); [[ -n "${2:-}" ]] && fixes+=("$1|$2"); return 0; }

need() { # need <cmd> <fix command>
  if command -v "$1" >/dev/null 2>&1; then ok "$1"; else bad "$1 missing" "$2"; fi
}

version_at_least() { # version_at_least <have> <want>
  [[ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -1)" == "$2" ]]
}

echo "Tools"
need git "brew install git   # or: sudo apt install git"
need python3 "brew install python   # or: https://www.python.org/downloads/"
need node "brew install node@22 && brew link --overwrite --force node@22   # or: nvm install 22"
need npm "brew install node@22 && brew link --overwrite --force node@22   # npm ships with Node"
need uv "curl -LsSf https://astral.sh/uv/install.sh | sh"
need aws "https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html   # AWS CLI v2.32.0+"
need agentcore "npm i -g @aws/agentcore"
need jq "brew install jq   # or: sudo apt install jq"
command -v gitleaks >/dev/null 2>&1 && ok "gitleaks" || warn "gitleaks missing: make secrets will be skipped" "brew install gitleaks"
command -v kiro-cli >/dev/null 2>&1 || command -v kiro >/dev/null 2>&1 && ok "kiro" || warn "Kiro CLI not on PATH (fine if you use the Kiro IDE)" "https://kiro.dev/downloads/   # only if you want the CLI"

if command -v python3 >/dev/null 2>&1; then
  pyv=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')
  version_at_least "$pyv" "3.12" && ok "python $pyv" || bad "python $pyv, need 3.12+" "brew install python   # macOS; Linux: sudo apt install python3.12, then make python3 point at it"
fi
if command -v node >/dev/null 2>&1; then
  nodev=$(node -v | tr -d v)
  version_at_least "$nodev" "22.0.0" && ok "node $nodev" || bad "node $nodev, need 22+ (Vega apps require it)" "brew install node@22 && brew link --overwrite --force node@22   # or: nvm install 22 && nvm use 22"
fi

echo "Fire TV (Vega)"
case "$(uname -s)" in
  Darwin|Linux) ok "OS $(uname -s) can run the Vega SDK" ;;
  *) warn "Vega SDK runs on macOS or Linux only: on this laptop, work on the agent/infra or use web/dashboard/tv.html" ;;
esac
command -v vega >/dev/null 2>&1 && ok "vega CLI $(vega --version 2>/dev/null | head -1)" || warn "vega CLI missing (needed only on device laptops)" "see devices/vega/README.md for the Vega SDK install"
[[ -d devices/vega/app/node_modules ]] && ok "Vega app deps installed" || warn "Vega app deps missing" "(cd devices/vega/app && npm install)"
grep -q "REPLACE-ME" devices/vega/app/src/config.ts 2>/dev/null && warn "Vega app has no API URL yet" "make vega-config" || ok "Vega app API URL set"

echo "AWS"
profile_flag=""
[[ -n "${AWS_PROFILE:-}" ]] && profile_flag=" --profile ${AWS_PROFILE}"
profile_region=""
command -v aws >/dev/null 2>&1 && profile_region=$(aws configure get region 2>/dev/null || true)
if [[ -n "${AWS_REGION:-}" ]]; then
  ok "region ${AWS_REGION}"
else
  export AWS_REGION="us-east-1"  # kit default; matches the Makefile
  ok "region us-east-1 (default; set AWS_REGION in .env.local to change it)"
fi
if [[ -n "$profile_region" && "$profile_region" != "$AWS_REGION" ]]; then
  warn "your AWS profile says ${profile_region} but the kit uses ${AWS_REGION}" \
    "aws configure set region ${AWS_REGION}${profile_flag}   # so plain aws commands match the kit"
fi

# deny_list <resource-arn> <action...>: prints the actions IAM policy simulation does not allow.
# Returns 2 if the simulation itself could not run (no iam:SimulatePrincipalPolicy).
deny_list() {
  local res="$1"; shift
  local out
  out=$(aws iam simulate-principal-policy --policy-source-arn "$principal" --action-names "$@" \
    --resource-arns "$res" --query "EvaluationResults[?EvalDecision!='allowed'].EvalActionName" \
    --output text 2>/dev/null) || return 2
  [[ "$out" == "None" ]] && out=""
  printf '%s' "$out" | tr '\t' ' '
}

if command -v aws >/dev/null 2>&1; then
  awsv=$(aws --version 2>&1 | sed -nE 's#^aws-cli/([0-9.]+).*#\1#p')
  if [[ -n "$awsv" ]] && version_at_least "$awsv" "2.32.0"; then
    ok "aws-cli $awsv (has 'aws login')"
  else
    bad "aws-cli ${awsv:-unknown}, need 2.32.0+ for 'aws login'" \
      "https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html   # reinstall/upgrade, then: aws --version"
  fi

  caller=$(aws sts get-caller-identity --query '[Account,Arn]' --output text 2>/dev/null || true)
  acct=$(printf '%s' "$caller" | cut -f1)
  arn=$(printf '%s' "$caller" | cut -f2)
  if [[ -n "$acct" && "$acct" != "None" ]]; then
    ok "signed in to account ****${acct: -4}${AWS_PROFILE:+ (profile ${AWS_PROFILE})}"

    # Turn the caller ARN into something the IAM simulator accepts (never printed: it holds the account id).
    principal=""; kind=""; name=""; guessed_arn=0
    case "$arn" in
      *:root) kind="root" ;;
      *:user/*) kind="user"; principal="$arn"; name="${arn##*/}" ;;
      *:assumed-role/*)
        kind="role"; name=$(printf '%s' "$arn" | cut -d/ -f2)
        principal=$(aws iam get-role --role-name "$name" --query Role.Arn --output text 2>/dev/null || true)
        if [[ -z "$principal" || "$principal" == "None" ]]; then
          principal="arn:aws:iam::${acct}:role/${name}"; guessed_arn=1  # no iam:GetRole: path unknown
        fi
        ;;
    esac
    if [[ "$kind" == "user" ]]; then
      admin_fix="aws iam attach-user-policy --user-name ${name} --policy-arn arn:aws:iam::aws:policy/AdministratorAccess   # run as an account admin"
    else
      admin_fix="aws iam attach-role-policy --role-name ${name} --policy-arn arn:aws:iam::aws:policy/AdministratorAccess   # run as an account admin"
    fi

    if [[ "$kind" == "user" ]]; then
      sim_fix="aws iam put-user-policy --user-name ${name} --policy-name doctor-check --policy-document '{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"iam:SimulatePrincipalPolicy\",\"iam:GetRole\"],\"Resource\":\"*\"}]}'   # run as an account admin"
    else
      sim_fix="aws iam put-role-policy --role-name ${name} --policy-name doctor-check --policy-document '{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"iam:SimulatePrincipalPolicy\",\"iam:GetRole\"],\"Resource\":\"*\"}]}'   # run as an account admin"
    fi

    region="${AWS_REGION}"
    qualifier="hnb659fds"
    bootstrapped=0
    if aws ssm get-parameter --name "/cdk-bootstrap/${qualifier}/version" --region "$region" >/dev/null 2>&1; then
      bootstrapped=1
      ok "CDK bootstrapped in ${region}"
    else
      warn "CDK not bootstrapped in ${region} (or no ssm:GetParameter): the first agentcore deploy bootstraps it and needs admin rights" \
        "make deploy   # the first deploy bootstraps CDK in this account+region"
    fi

    if [[ "$kind" == "root" ]]; then
      warn "signed in as the root user: it can do everything, but use an IAM user or role for the hackathon" \
        "aws logout && aws login${profile_flag}   # off camera (it prints the full account id); sign in as an IAM user or role"
    elif [[ -z "$principal" ]]; then
      warn "signed in with an identity doctor can't check (not an IAM user or role), skipped the permission check" "aws logout && aws login${profile_flag}   # off camera; sign in to the console as an IAM user or role"
    else
      # What the team actually does: run the agent locally (Bedrock + AgentCore memory), deploy through
      # the CDK bootstrap roles, then read stack status and logs.
      runtime_actions=(bedrock:InvokeModel bedrock:InvokeModelWithResponseStream bedrock:ListFoundationModels
        bedrock:ListInferenceProfiles bedrock-agentcore:InvokeAgentRuntime bedrock-agentcore:CreateEvent
        bedrock-agentcore:ListEvents bedrock-agentcore:RetrieveMemoryRecords cloudformation:DescribeStacks cloudformation:DescribeStackEvents
        logs:FilterLogEvents ssm:GetParameter)
      denied=$(deny_list "*" "${runtime_actions[@]}"); rc=$?
      if (( rc == 2 )); then
        if (( guessed_arn )); then why="needs iam:GetRole and iam:SimulatePrincipalPolicy"; else why="needs iam:SimulatePrincipalPolicy"; fi
        warn "can't run the IAM permission check (${why}); deploy will be the real test" "$sim_fix"
      else
        [[ -z "$denied" ]] && ok "IAM allows Bedrock, AgentCore, CloudFormation and logs" \
          || bad "IAM denies: ${denied}" "$admin_fix"

        cdk_roles=()
        for r in deploy file-publishing image-publishing lookup; do
          cdk_roles+=("arn:aws:iam::${acct}:role/cdk-${qualifier}-${r}-role-${acct}-${region}")
        done
        denied=""; unchecked=0
        for res in "${cdk_roles[@]}"; do
          d=$(deny_list "$res" sts:AssumeRole); rc=$?
          (( rc == 2 )) && unchecked=1
          [[ -n "$d" ]] && denied="cdk roles"
        done
        if [[ -n "$denied" ]]; then
          bad "IAM denies sts:AssumeRole on the CDK deploy roles, so agentcore deploy will fail" "$admin_fix"
        elif (( unchecked )); then
          warn "couldn't check sts:AssumeRole on the CDK deploy roles; deploy will be the real test" "$sim_fix"
        else
          ok "IAM allows assuming the CDK deploy roles (agentcore deploy)"
        fi

        if (( bootstrapped == 0 )); then
          denied=$(deny_list "*" cloudformation:CreateChangeSet cloudformation:ExecuteChangeSet iam:CreateRole \
            iam:AttachRolePolicy iam:PutRolePolicy iam:PassRole s3:CreateBucket ecr:CreateRepository ssm:PutParameter)
          [[ -z "$denied" ]] && ok "IAM allows CDK bootstrap" || bad "IAM denies what CDK bootstrap needs: ${denied}" "$admin_fix"
        fi
      fi
    fi

    model="${MODEL_ID:-global.anthropic.claude-sonnet-5-5}"
    if aws bedrock list-inference-profiles --query "inferenceProfileSummaries[].inferenceProfileId" --output text 2>/dev/null | tr '\t' '\n' | grep -qx "$model" \
      || aws bedrock list-foundation-models --query "modelSummaries[].modelId" --output text 2>/dev/null | tr '\t' '\n' | grep -qx "$model"; then
      ok "Bedrock model $model is listed (Anthropic models also need the one-time use-case form in the Bedrock playground)"
    else
      warn "Bedrock model $model not listed in ${region}" \
        "aws bedrock list-inference-profiles --region ${region} --query 'inferenceProfileSummaries[].inferenceProfileId' --output text | tr '\\t' '\\n' | grep anthropic   # pick one, set MODEL_ID=<id> in .env.local"
    fi
  else
    bad "not signed in to AWS (or the 12h aws login session expired)" "aws login${profile_flag}   # off camera (it prints the full account id); --remote if no browser; your IAM user/role needs the SignInLocalDevelopmentAccess policy"
  fi
fi

echo "Repo"
[[ -d agentcore/cdk/node_modules ]] && ok "CDK deps installed" || bad "CDK deps missing" "make setup"
python3 -c 'import strands' >/dev/null 2>&1 && ok "Python deps installed" || bad "Python deps missing" "make setup"
api=$(jq -r '.. | .ApiUrl? // empty' agentcore/.cli/deployed-state.json 2>/dev/null | head -1)
[[ -n "$api" ]] && ok "team stack deployed (ApiUrl recorded)" || warn "no deployed stack recorded: deploy the night before" "make deploy"
[[ "$(git config user.name)" != "" ]] && ok "git user is set" || bad "git user not set" "git config --global user.name 'Your Name' && git config --global user.email you@example.com"

echo
echo "Manual, off camera: Amazon Developer account signed in at developer.amazon.com, Do Not Disturb on."
if (( ${#fixes[@]} > 0 )); then
  echo
  echo "How to fix (run these, then make doctor again):"
  printed="|"
  for f in "${fixes[@]}"; do
    cmd="${f#*|}"
    [[ "$printed" == *"|${cmd}|"* ]] && continue  # same fix already shown
    printed="${printed}${cmd}|"
    whats=""
    for g in "${fixes[@]}"; do [[ "${g#*|}" == "$cmd" ]] && whats="${whats:+$whats; }${g%%|*}"; done
    printf '  \033[1m%s\033[0m\n    %s\n' "$whats" "$cmd"
  done
fi
if (( fails > 0 )); then
  echo
  echo "$fails check(s) failed."
  exit 1
fi
echo "All required checks passed."
