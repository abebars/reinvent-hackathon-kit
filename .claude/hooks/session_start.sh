#!/usr/bin/env bash
# Claude Code SessionStart hook: the Kiro "check the team is in sync" hook. Output goes into Claude's context.
cd "$(git rev-parse --show-toplevel)" || exit 0
git fetch -q 2>/dev/null
behind=$(git rev-list --count HEAD..@{u} 2>/dev/null || echo 0)
if [ "$behind" -gt 0 ]; then
  echo "This laptop is $behind commit(s) behind the team. Tell the user to run: git pull --rebase"
else
  echo "In sync with the team."
fi
exit 0
