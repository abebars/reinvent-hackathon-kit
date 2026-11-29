#!/usr/bin/env bash
# Laptop preflight for game day. Safe to run on camera: prints no secrets and masks the account id.
# Usage: make doctor   (reads AWS_PROFILE / AWS_REGION / MODEL_ID from .env.local if present)
set -uo pipefail
cd "$(dirname "$0")/.."

if [[ -f .env.local ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env.local >/dev/null 2>&1
  set +a
fi

fails=0
ok()   { printf '  \033[32mok\033[0m    %s\n' "$1"; }
warn() { printf '  \033[33mwarn\033[0m  %s\n' "$1"; }
bad()  { printf '  \033[31mFAIL\033[0m  %s\n' "$1"; fails=$((fails + 1)); }

need() { # need <cmd> <hint>
  if command -v "$1" >/dev/null 2>&1; then ok "$1"; else bad "$1 missing: $2"; fi
}

version_at_least() { # version_at_least <have> <want>
  [[ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -1)" == "$2" ]]
}

echo "Tools"
need git "install git"
need python3 "install Python 3.12+"
need node "install Node 22+"
need npm "comes with Node"
need uv "https://docs.astral.sh/uv/"
need aws "install AWS CLI v2"
need agentcore "npm i -g @aws/agentcore"
need jq "brew install jq / apt install jq"
command -v gitleaks >/dev/null 2>&1 && ok "gitleaks" || warn "gitleaks missing: make secrets will be skipped (brew install gitleaks)"
command -v kiro-cli >/dev/null 2>&1 || command -v kiro >/dev/null 2>&1 && ok "kiro" || warn "Kiro CLI not on PATH (fine if you use the Kiro IDE)"

if command -v python3 >/dev/null 2>&1; then
  pyv=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')
  version_at_least "$pyv" "3.12" && ok "python $pyv" || bad "python $pyv, need 3.12+"
fi
if command -v node >/dev/null 2>&1; then
  nodev=$(node -v | tr -d v)
  version_at_least "$nodev" "22.0.0" && ok "node $nodev" || bad "node $nodev, need 22+ (Vega apps require it)"
fi

echo "Fire TV (Vega)"
case "$(uname -s)" in
  Darwin|Linux) ok "OS $(uname -s) can run the Vega SDK" ;;
  *) warn "Vega SDK runs on macOS or Linux only: on this laptop, work on the agent/infra or use web/dashboard/tv.html" ;;
esac
command -v vega >/dev/null 2>&1 && ok "vega CLI $(vega --version 2>/dev/null | head -1)" || warn "vega CLI missing: see devices/vega/README.md (needed only on device laptops)"
[[ -d devices/vega/app/node_modules ]] && ok "Vega app deps installed" || warn "Vega app deps missing: cd devices/vega/app && npm install"
grep -q "REPLACE-ME" devices/vega/app/src/config.ts 2>/dev/null && warn "Vega app has no API URL yet: make vega-config" || ok "Vega app API URL set"

echo "AWS"
if [[ -z "${AWS_REGION:-}" ]]; then
  bad "AWS_REGION not set (put it in .env.local)"
else
  ok "region ${AWS_REGION}"
fi
if command -v aws >/dev/null 2>&1; then
  acct=$(aws sts get-caller-identity --query Account --output text 2>/dev/null || true)
  if [[ -n "$acct" && "$acct" != "None" ]]; then
    ok "signed in to account ****${acct: -4}${AWS_PROFILE:+ (profile ${AWS_PROFILE})}"
    model="${MODEL_ID:-global.anthropic.claude-sonnet-5-5}"
    if aws bedrock list-inference-profiles --query "inferenceProfileSummaries[].inferenceProfileId" --output text 2>/dev/null | tr '\t' '\n' | grep -qx "$model" \
      || aws bedrock list-foundation-models --query "modelSummaries[].modelId" --output text 2>/dev/null | tr '\t' '\n' | grep -qx "$model"; then
      ok "Bedrock model $model is listed"
    else
      warn "Bedrock model $model not listed in ${AWS_REGION:-this region}: request access or set MODEL_ID"
    fi
  else
    bad "not signed in to AWS: run 'aws sso login' off camera"
  fi
fi

echo "Repo"
[[ -d agentcore/cdk/node_modules ]] && ok "CDK deps installed" || bad "CDK deps missing: run make setup"
python3 -c 'import strands' >/dev/null 2>&1 && ok "Python deps installed" || bad "Python deps missing: run make setup"
api=$(jq -r '.. | .ApiUrl? // empty' agentcore/.cli/deployed-state.json 2>/dev/null | head -1)
[[ -n "$api" ]] && ok "team stack deployed (ApiUrl recorded)" || warn "no deployed stack recorded: deploy the night before (make deploy)"
[[ "$(git config user.name)" != "" ]] && ok "git user is set" || bad "git user not set: git config user.name / user.email"

echo
echo "Manual, off camera: Amazon Developer account signed in at developer.amazon.com, Do Not Disturb on."
if (( fails > 0 )); then
  echo "$fails check(s) failed."
  exit 1
fi
echo "All required checks passed."
