#!/usr/bin/env bash
# End-to-end smoke test against the deployed stack: ./scripts/smoke_test.sh <ApiUrl>
set -euo pipefail
API="${1:?usage: smoke_test.sh <ApiUrl>  (agentcore status shows it)}"
API="${API%/}"
DEV="smoke-$(date +%s)"

step() { printf '\n== %s\n' "$1"; }

step "POST /events"
curl -fsS -X POST "$API/events" -H 'content-type: application/json' \
  -d "{\"deviceId\":\"$DEV\",\"kind\":\"smoke.ping\",\"data\":{\"ok\":true}}"

step "POST /ask (agent round trip, asks it to act on the device)"
time curl -fsS -X POST "$API/ask" -H 'content-type: application/json' \
  -d "{\"prompt\":\"Say hello on device $DEV in five words or fewer.\",\"actorId\":\"$DEV\"}"

step "GET /commands (the agent's command should be waiting)"
curl -fsS "$API/commands?deviceId=$DEV"

step "GET /events (timeline)"
curl -fsS "$API/events?limit=5" | head -c 800
printf '\n\nsmoke test passed\n'
