#!/usr/bin/env bash
# Secrets scan. Uses gitleaks when installed, otherwise a fast grep fallback.
#   --all                     working tree + full git history
#   --staged-and-worktree     what you're about to commit (default)
set -uo pipefail
MODE="${1:---staged-and-worktree}"
cd "$(git rev-parse --show-toplevel)"

fail=0
if git ls-files | grep -E '(^|/)\.env($|\.)|\.pem(\.crt)?$|\.key$|devices/iot/certs/' | grep -v '\.example$'; then
  echo "ERROR: tracked files that must never be committed (above)."; fail=1
fi

if command -v gitleaks >/dev/null 2>&1; then
  if [ "$MODE" = "--all" ]; then
    gitleaks git --redact --no-banner . || fail=1
  fi
  gitleaks dir --redact --no-banner . || fail=1
else
  echo "gitleaks not found (brew install gitleaks); running grep fallback."
  if git grep -nIE '(AKIA|ASIA)[0-9A-Z]{16}|aws_secret_access_key\s*=|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[0-9A-Za-z-]+|ghp_[0-9A-Za-z]{36}|sk-[A-Za-z0-9]{32,}' -- . ':!scripts/secrets_scan.sh'; then
    echo "ERROR: possible secret (above)."; fail=1
  fi
fi

[ $fail -eq 0 ] && echo "secrets scan: clean"
exit $fail
