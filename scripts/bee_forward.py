#!/usr/bin/env python3
"""Forward `bee stream --json` lines to POST /events, one request per line.

    bee stream --types new-utterance --json | python3 scripts/bee_forward.py https://<ApiUrl>

Used by scripts/bee-stream.sh instead of `--webhook-endpoint`, which needs a body template in newer Bee CLIs.
Each JSON line is posted as is: the device API accepts the raw Bee event or the {"type","data"} wrapper.
QUIET=1 hides the transcript. Standard library only.

Noisy room filters (both optional, both read from the environment):
  BEE_SPEAKER=<label>        forward only lines whose speaker label matches (each line prints its label, so say a
                             line, look at the label, and set it). Comma-separated for more than one.
  BEE_KEYWORDS=<w1>,<w2>     forward only lines that contain one of these words or phrases (case-insensitive).
                             BEE_KEYWORDS=demo uses the séance cue words plus the wake words.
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


# The séance cue words (web/dashboard/seance-cues.js) plus the agent's wake words.
DEMO_KEYWORDS = [
    "ghost",
    "spirits",
    "call upon",
    "here present",
    "introduce",
    "introduction",
    "money",
    "spend",
    "dinner",
    "hardest",
    "being dead",
    "not answering",
    "asking the questions",
    "remote",
    "may enter",
    "is the ear",
    "are the door",
]


def speaker_of(event: dict) -> str:
    inner = event.get("data") if isinstance(event.get("data"), dict) else event
    utterance = inner.get("utterance") if isinstance(inner, dict) else None
    return str((utterance or {}).get("speaker") or "") if isinstance(utterance, dict) else ""


def parse_list(value: str | None) -> list[str]:
    return [v.strip().lower() for v in (value or "").split(",") if v.strip()]


def keywords_from_env(value: str | None) -> list[str]:
    words = parse_list(value)
    return DEMO_KEYWORDS if words == ["demo"] else words


def keep(text: str, speaker: str, speakers: list[str], keywords: list[str]) -> str | None:
    """None to forward the line, else why it was dropped."""
    if speakers and speaker.lower() not in speakers:
        return f"speaker {speaker or '?'}"
    if keywords and not any(k in text.lower() for k in keywords):
        return "no cue word"
    return None


def post(url: str, event: dict) -> int:
    req = urllib.request.Request(  # noqa: S310 - https checked in main
        url, data=json.dumps(event).encode(), headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=10) as resp:  # noqa: S310
        return resp.status


def forward(
    lines, url: str, quiet: bool, out=sys.stdout, speakers: list[str] | None = None, keywords: list[str] | None = None
) -> int:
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
        speaker = speaker_of(event)
        dropped = keep(text, speaker, speakers or [], keywords or [])
        if dropped:
            print(f"   dropped ({dropped}) [{speaker}] {'' if quiet else text}", file=out, flush=True)
            continue
        try:
            status = post(url, event)
            sent += 1
            print(f"-> {status} [{speaker}] {'' if quiet else text}", file=out, flush=True)
        except Exception as err:  # noqa: BLE001 - keep streaming whatever one request does
            print(f"-> failed ({type(err).__name__}: {err})", file=out, flush=True)
    return sent


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
        print("usage: bee stream --json ... | bee_forward.py https://<ApiUrl>", file=sys.stderr)
        return 2
    speakers = parse_list(os.environ.get("BEE_SPEAKER"))
    keywords = keywords_from_env(os.environ.get("BEE_KEYWORDS"))
    if speakers or keywords:
        print(f"bee-forward: only speaker {speakers or 'any'}, only lines with {keywords or 'any words'}", flush=True)
    url = sys.argv[1].rstrip("/") + "/events"
    forward(iter(sys.stdin.readline, ""), url, os.environ.get("QUIET") == "1", speakers=speakers, keywords=keywords)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
