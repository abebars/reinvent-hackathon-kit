#!/usr/bin/env python3
"""Time the Bee path: how long from a spoken (or posted) line to the ghosts acting on the TV.

Modes (standard library only):
  api   post a Bee-shaped line to POST /events (the same JSON `bee stream` sends) and time
        door  = POST until the bee.utterance is on the timeline
        agent = POST until the agent's first reply or TV command
  bee   the real Bee: say the line, press Enter as you finish, and it times
        bee   = Enter until the Bee line reaches the timeline (Bee app + Bee cloud + bee stream)
        agent = Enter until the agent's first reply or TV command

Examples:
  python scripts/bee_latency.py api --api https://<id>.execute-api.us-east-1.amazonaws.com
  python scripts/bee_latency.py api --api ... --no-wake     # door only, the ghosts stay asleep
  python scripts/bee_latency.py bee --api ...               # with scripts/bee-stream.sh running
Wake lines put a ghost on the TV, so run them in rehearsal, not mid-demo.
"""

from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
import uuid

BEE_DEVICE = "bee-1"


def now_ms() -> int:
    return int(time.time() * 1000)


def bee_payload(text: str) -> dict:
    """The shape `bee stream --webhook-endpoint` posts, so the real handler path runs."""
    return {
        "type": "new-utterance",
        "data": {"utterance": {"text": text, "speaker": "latency-check"}, "conversation_uuid": "latency-check"},
    }


def _check(url: str) -> str:
    if not url.startswith("https://") and not url.startswith("http://127.0.0.1"):
        raise SystemExit(f"--api must be https://, got {url!r}")
    return url


def post_json(url: str, body: dict) -> dict:
    req = urllib.request.Request(  # noqa: S310 - scheme checked
        _check(url), data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=15) as resp:  # noqa: S310
        return json.loads(resp.read() or b"{}")


def get_events(api: str, since_ms: int) -> list[dict]:
    query = urllib.parse.urlencode({"since": since_ms, "limit": 200})
    with urllib.request.urlopen(_check(f"{api}/events?{query}"), timeout=15) as resp:  # noqa: S310
        return json.loads(resp.read() or b"{}").get("events", [])


def find_utterance(events: list[dict], marker: str | None) -> dict | None:
    """The oldest bee.utterance (containing marker, if given)."""
    hits = [
        e
        for e in events
        if e.get("kind") == "bee.utterance" and (marker is None or marker in str((e.get("data") or {}).get("text", "")))
    ]
    return min(hits, key=lambda e: str(e.get("sk", ""))) if hits else None


def find_agent_action(events: list[dict], utterance: dict) -> dict | None:
    """The first thing the agent did after the utterance: a reply, an error, or a TV command."""
    hits = [
        e
        for e in events
        if int(e.get("ts", 0)) >= int(utterance.get("ts", 0))
        and e.get("sk") != utterance.get("sk")
        and (str(e.get("kind", "")).startswith(("agent.", "command.")) or e.get("source") == "agent")
    ]
    return min(hits, key=lambda e: str(e.get("sk", ""))) if hits else None


def wait_for(
    api: str, since_ms: int, marker: str | None, wake: bool, timeout_s: float
) -> tuple[dict | None, dict | None]:
    deadline = time.time() + timeout_s
    utterance = action = None
    while time.time() < deadline:
        events = get_events(api, since_ms)
        utterance = utterance or find_utterance(events, marker)
        if utterance and (not wake or action):
            break
        if utterance:
            action = find_agent_action(events, utterance)
            if action:
                break
        time.sleep(0.5)
    return utterance, action


def report(label: str, t0: int, utterance: dict | None, action: dict | None, wake: bool) -> int:
    if not utterance:
        print("FAIL: no bee.utterance on the timeline. Is bee-stream running, and is the API URL right?")
        return 1
    text = (utterance.get("data") or {}).get("text")
    print(f"{label:<6} {int(utterance['ts']) - t0:>6} ms   bee.utterance: {text!r}")
    if not wake:
        return 0
    if not action:
        print("FAIL: the line arrived but the agent did nothing. Wake word in it? Any agent.error on the dashboard?")
        return 1
    what = f"{action.get('kind')} on {action.get('deviceId')}"
    print(f"{'agent':<6} {int(action['ts']) - t0:>6} ms   first agent action: {what}")
    if action.get("kind") == "agent.error":
        print(f"       error: {(action.get('data') or {}).get('message')}")
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["api", "bee"])
    parser.add_argument("--api", required=True, help="the deployed ApiUrl")
    parser.add_argument("--line", default="Ghosts, are you there?", help="what to post or say")
    parser.add_argument("--no-wake", action="store_true", help="api mode: post a line without the wake word")
    parser.add_argument("--timeout", type=float, default=45)
    args = parser.parse_args()
    api = args.api.rstrip("/")

    if args.mode == "api":
        marker = uuid.uuid4().hex[:6]
        text = f"latency check {marker}" if args.no_wake else f"{args.line} (check {marker})"
        t0 = now_ms()
        post_json(f"{api}/events", bee_payload(text))
        print(f"posted {now_ms() - t0} ms")
        found = wait_for(api, t0 - 2000, marker, not args.no_wake, args.timeout)
        return report("door", t0, *found, wake=not args.no_wake)

    asked = now_ms()  # only Bee lines that arrive after this count, so earlier chatter is ignored
    input(f'Say "{args.line}" next to the Bee, and press Enter the moment you finish... ')
    t0 = now_ms()
    found = wait_for(api, asked, None, True, args.timeout)
    return report("bee", t0, *found, wake=True)


if __name__ == "__main__":
    raise SystemExit(main())
