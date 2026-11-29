#!/usr/bin/env bash
# Claude Code PostToolUse hook (Edit/Write): the Kiro "lint on save" and "secrets scan after writes" hooks,
# scoped to the one file just edited so it stays fast. Exit 2 sends the message back to Claude.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 0

file=$(jq -r '.tool_input.file_path // empty' 2>/dev/null)
[ -n "$file" ] && [ -f "$file" ] || exit 0

# 1. Lint and format Python (best effort: skipped until `make setup` installs ruff).
if [[ "$file" == *.py ]] && command -v ruff >/dev/null 2>&1; then
  ruff check --fix --quiet "$file" >/dev/null 2>&1
  ruff format --quiet "$file" >/dev/null 2>&1
fi

# 2. Secrets scan on that file. The repo goes public and screens are livestreamed.
case "$file" in
  *.pem|*.key|*.pem.crt|*/devices/iot/certs/*)
    echo "SECRETS: $file is a certificate or key. It must never be in the repo; move it to devices/iot/certs/ (gitignored)." >&2
    exit 2 ;;
esac
if command -v gitleaks >/dev/null 2>&1; then
  if ! gitleaks dir --redact --no-banner --log-level error "$file" >/dev/null 2>&1; then
    echo "SECRETS: gitleaks flagged $file. Remove the secret now and tell the human to rotate it." >&2
    exit 2
  fi
elif grep -nIE '(AKIA|ASIA)[0-9A-Z]{16}|aws_secret_access_key\s*=|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[0-9A-Za-z-]+|ghp_[0-9A-Za-z]{36}|sk-[A-Za-z0-9]{32,}' "$file" >/dev/null 2>&1; then
  echo "SECRETS: possible secret in $file (line numbers hidden for the livestream). Remove it now and tell the human to rotate it." >&2
  exit 2
fi
exit 0
