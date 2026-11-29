#!/usr/bin/env bash
# Typed fallback for the Bee: post a line exactly as `bee stream` would, so the same wake word,
# reply window and demo session apply.   API_URL=https://... ./scripts/bee-say.sh "Ghosts, are you there?"
set -euo pipefail
API_URL="${API_URL:-}"; API_URL="${API_URL%/}"
case "$API_URL" in https://*) ;; *) echo "set API_URL=https://<ApiUrl>"; exit 2 ;; esac
LINE="${*:?usage: bee-say.sh \"Ghosts, ...\"}"
BODY=$(python3 -c 'import json,sys; print(json.dumps({"type":"new-utterance","data":{"utterance":{"text":sys.argv[1],"speaker":"typed"},"conversation_uuid":"typed-fallback"}}))' "$LINE")
curl -fsS -X POST "$API_URL/events" -H 'content-type: application/json' -d "$BODY"; echo
