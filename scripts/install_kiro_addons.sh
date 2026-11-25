#!/usr/bin/env bash
# Installs vetted third-party Kiro add-ons into .kiro/skills/vendor/ (gitignored, never committed).
# Sources and licenses: docs/KIRO_ADDONS.md. Re-run any time; it's idempotent.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
VENDOR=".kiro/skills/vendor"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$VENDOR"

fetch() { # repo, then folders to copy (relative to repo root)
  local repo="$1"; shift
  git clone --depth 1 --quiet "https://github.com/$repo" "$TMP/$(basename "$repo")"
  for path in "$@"; do
    rm -rf "$VENDOR/$(basename "$path")"
    cp -R "$TMP/$(basename "$repo")/$path" "$VENDOR/"
    echo "installed $(basename "$path")  <- $repo/$path"
  done
}

# AWS Agent Toolkit (Apache-2.0): AgentCore + core AWS skills
fetch aws/agent-toolkit-for-aws \
  plugins/aws-agents/skills/agents-get-started plugins/aws-agents/skills/agents-build \
  plugins/aws-agents/skills/agents-connect plugins/aws-agents/skills/agents-deploy \
  plugins/aws-agents/skills/agents-debug plugins/aws-agents/skills/agents-optimize \
  plugins/aws-core/skills/cdk plugins/aws-core/skills/bedrock || echo "WARN: aws/agent-toolkit-for-aws layout changed; see docs/KIRO_ADDONS.md"

# Strands skill (Apache-2.0)
fetch strands-agents/harness-sdk .agents/skills/strands || echo "WARN: strands skill path changed"

# Anthropic skills (Apache-2.0 per folder LICENSE.txt)
fetch anthropics/skills skills/frontend-design skills/webapp-testing skills/pptx skills/skill-creator || echo "WARN: anthropics/skills layout changed"

# Fire TV only: Amazon Devices skills (MIT)
if [ "${WITH_FIRETV:-0}" = "1" ]; then
  fetch AmazonAppDev/devices-agent-skills skills/rn-tv-ui-best-practices || true
fi

echo "Done. Kiro loads skills from .kiro/skills/**; vendor/ is gitignored."
