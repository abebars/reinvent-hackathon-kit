#!/usr/bin/env bash
# Stream the Bee wearable into the device API, and keep it streaming.
#
#   API_URL=https://<id>.execute-api.us-east-1.amazonaws.com ./scripts/bee-stream.sh
#   make bee-stream            # reads API_URL from the deployed stack
#
# `bee stream` delivers at most once: lines spoken while it is disconnected are lost, so this
# restarts it the moment it exits. Ctrl-C stops it for good.
# QUIET=1 hides the transcript in this terminal (the screen is livestreamed).
# Once, off camera: install the Bee CLI, `bee login`, and turn on Developer Mode in the Bee app.
set -uo pipefail

API_URL="${1:-${API_URL:-}}"
API_URL="${API_URL%/}"
case "$API_URL" in
  https://*) ;;
  *) echo "usage: API_URL=https://<ApiUrl> $0   (agentcore status or make smoke shows it)"; exit 2 ;;
esac
command -v python3 >/dev/null || { echo "python3 not found"; exit 2; }
command -v bee >/dev/null || { echo "bee CLI not found: install it and run 'bee login' first (see docs/bee-streaming.md)"; exit 2; }

trap 'echo; echo "bee-stream: stopped"; exit 0' INT TERM

backoff=1
while true; do
  echo "bee-stream: $(date +%H:%M:%S) streaming to $API_URL/events (wake word: ghost)"
  started=$(date +%s)
  # Pipe the JSON stream through our forwarder (newer Bee CLIs need a body template for --webhook-endpoint).
  bee stream --types new-utterance --json | python3 "$(dirname "$0")/bee_forward.py" "$API_URL"
  code=${PIPESTATUS[0]}
  # A run that lasted a while was a real connection: reconnect fast. Quick failures back off up to 5 s.
  if [ $(( $(date +%s) - started )) -gt 30 ]; then backoff=1; fi
  echo "bee-stream: $(date +%H:%M:%S) stream exited ($code), reconnecting in ${backoff}s"
  sleep "$backoff"
  backoff=$(( backoff < 5 ? backoff + 2 : 5 ))
done
