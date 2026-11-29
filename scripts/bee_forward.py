#!/usr/bin/env python3
"""Forward `bee stream --json` lines to POST /events, one request per line.

    bee stream --types new-utterance --json | python3 scripts/bee_forward.py https://<ApiUrl>

Used by scripts/bee-stream.sh instead of `--webhook-endpoint`, which needs a body template in newer Bee CLIs.
Each JSON line is posted as is: the device API accepts the raw Bee event or the {"type","data"} wrapper.
QUIET=1 hides the transcript. Standard library only.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request


def utterance_text(event: dict) -> str | None:
    """The spoken text, if this is a new-utterance event (raw or wrapped), else None."""
    inner = event.get("data") if isinstance(event.get("data"), dict) else event
    utterance = inner.get("utterance") if isinstance(inner, dict) else None
    return str(utterance.get("text") or "") if isinstance(utterance, dict) else None


def post(url: str, event: dict) -> int:
    req = urllib.request.Request(  # noqa: S310 - https checked in main
        url, data=json.dumps(event).encode(), headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=10) as resp:  # noqa: S310
        return resp.status


def forward(lines, url: str, quiet: bool, out=sys.stdout) -> int:
    sent = 0
    for raw in lines:
        raw = raw.strip()
        if not raw.startswith("{"):
            continue  # banners and status lines from the CLI
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        text = utterance_text(event)
        if text is None:
            print(f"   skipped (not an utterance): {raw[:160]}", file=out, flush=True)
            continue
        try:
            status = post(url, event)
            sent += 1
            print(f"-> {status} {'' if quiet else text}", file=out, flush=True)
        except Exception as err:  # noqa: BLE001 - keep streaming whatever one request does
            print(f"-> failed ({type(err).__name__}: {err})", file=out, flush=True)
    return sent


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
        print("usage: bee stream --json ... | bee_forward.py https://<ApiUrl>", file=sys.stderr)
        return 2
    forward(iter(sys.stdin.readline, ""), sys.argv[1].rstrip("/") + "/events", os.environ.get("QUIET") == "1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
