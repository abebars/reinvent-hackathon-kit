#!/usr/bin/env python3
"""Ghost Channels conductor: drive and check the demo scenes across the whole stack.

The scenes are what the presenter says on stage:
  summon      "I call upon the ghosts here present."   every ghost appears on the TV
  introduce   "Introduce yourself, ghosts."            each ghost gives a short introduction
  question    "Ghosts, <any question>"                 ONE ghost answers, with an emotion, and may ask a question back
  answer      the presenter answers the ghost          the ghost replies, and another ghost may join in
  question2   a second question                        the ghost asks back again
  decline     "I'm not answering that."                the ghosts back off with a joke and do not ask again

Modes (standard library only, except `puppet` which needs boto3):
  live      post each presenter line to the real API, watch the timeline, and check what the agent sent
  puppet    skip the agent and queue scripted commands for the TV, so the TV pieces can build without it
  selftest  run `live` against a fake API on localhost, no AWS needed

Examples:
  python scripts/ghost_conductor.py selftest
  python scripts/ghost_conductor.py live --api https://<id>.execute-api.us-east-1.amazonaws.com --step
  python scripts/ghost_conductor.py puppet --table <TableName> --device firetv-2 --dry-run
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EMOTIONS_FILE = ROOT / "contracts" / "emotions.json"
REGISTRY_FILE = ROOT / "app" / "agent" / "ghosts" / "ghosts.json"
MAX_WORDS = 25
DEFAULT_GHOST_COUNT = 3
# A last-line safety net for the livestream. The real filter is the agent prompt plus Bedrock Guardrails.
BLOCKED = ("fuck", "shit", "bitch", "bastard", "asshole")
# The ghosts know they are at re:Invent and should work an AWS joke in when it fits (a soft check).
AWS_TERMS = (
    "aws",
    "amazon",
    "re:invent",
    "reinvent",
    "s3",
    "glacier",
    "lambda",
    "ec2",
    "bedrock",
    "agentcore",
    "kiro",
    "nova",
    "polly",
    "dynamodb",
    "cloud",
    "region",
    "availability zone",
    "savings plan",
    "free tier",
    "cost explorer",
    "token",
    "bill",
    "stack",
    "serverless",
    "multi-az",
    "cloudformation",
    "cdk",
    "strands",
)
PLACEHOLDER_GHOSTS = [
    {"id": "ghost-a", "name": "Ghost A", "defaultEmotion": "smug"},
    {"id": "ghost-b", "name": "Ghost B", "defaultEmotion": "weary"},
    {"id": "ghost-c", "name": "Ghost C", "defaultEmotion": "flustered"},
]

SCENES = [
    {"name": "summon", "line": "I call upon the ghosts here present."},
    {"name": "introduce", "line": "Introduce yourself, ghosts."},
    {"name": "question", "line": "Ghosts, what is the winner of this team going to spend their money on?"},
    {"name": "answer", "line": "A very large team dinner, obviously."},
    {"name": "question2", "line": "Ghosts, which of you is the best dressed?"},
    {"name": "decline", "line": "Hey, I'm not answering that. I'm the one asking the questions here."},
]
ASK_SCENES = ("question", "question2")
REPLY_SCENES = ("answer", "decline")  # these lines carry no wake phrase: they answer a ghost's question


# ---- small helpers -----------------------------------------------------------------------------


def load_emotions() -> dict:
    return json.loads(EMOTIONS_FILE.read_text())["emotions"]


def load_registry() -> list[dict]:
    try:
        return json.loads(REGISTRY_FILE.read_text()).get("ghosts", [])
    except (OSError, json.JSONDecodeError):
        return []


def now_ms() -> int:
    return int(time.time() * 1000)


def words(text: str) -> int:
    return len(str(text or "").split())


def _check_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"expected an http(s) url, got {url!r}")
    return url


def post_json(url: str, body: dict, timeout: float) -> dict:
    request = urllib.request.Request(  # noqa: S310 - scheme checked above
        _check_url(url),
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
        return json.loads(response.read() or b"{}")


def get_json(url: str, timeout: float = 15) -> dict:
    with urllib.request.urlopen(_check_url(url), timeout=timeout) as response:  # noqa: S310
        return json.loads(response.read() or b"{}")


# ---- reading the timeline ----------------------------------------------------------------------


def bee_payload(line: str) -> dict:
    """The shape `bee stream --webhook-endpoint` posts, so the real Bee handler path is exercised."""
    return {
        "type": "new-utterance",
        "data": {"utterance": {"text": line, "speaker": "presenter"}, "conversation_uuid": "rehearsal"},
    }


def ghost_commands(events: list[dict], device: str) -> list[dict]:
    """The command.* timeline events for one device, oldest first, as {action, params, sk}."""
    found = []
    for event in events:
        kind = str(event.get("kind", ""))
        if kind.startswith("command.") and event.get("deviceId") == device:
            found.append(
                {"action": kind.removeprefix("command."), "params": event.get("data") or {}, "sk": event["sk"]}
            )
    return sorted(found, key=lambda c: c["sk"])


def talk_commands(commands: list[dict]) -> list[dict]:
    return [c for c in commands if c["action"] == "ghost" and c["params"].get("state") == "talk"]


def appear_commands(commands: list[dict]) -> list[dict]:
    return [c for c in commands if c["action"] == "ghost" and c["params"].get("state") == "appear"]


def repeated_line(commands: list[dict]) -> bool:
    """True if one ghost said the same line twice in a scene (the model called ghost_say twice)."""
    said = [
        (c["params"].get("ghostId"), " ".join(str(c["params"].get("text", "")).lower().split()))
        for c in talk_commands(commands)
    ]
    return len(said) != len(set(said))


def question_is_last(commands: list[dict]) -> bool:
    """If any ghost asks a question, the NEWEST ghost line must be a question: that is the only time the device API
    handler listens for the answer without a wake word."""
    talks = talk_commands(commands)
    return not any_asks(commands) or bool(talks[-1]["params"].get("asks"))


def any_asks(commands: list[dict]) -> bool:
    return any(c["params"].get("asks") for c in talk_commands(commands))


def fetch(api: str, since: int, device: str) -> list[dict]:
    query = urllib.parse.urlencode({"since": since, "limit": 200})
    return ghost_commands(get_json(f"{api}/events?{query}")["events"], device)


# ---- the checks --------------------------------------------------------------------------------


def check_line(params: dict, emotions: dict, allowed: dict[str, list[str]]) -> list[tuple[str, str]]:
    """Checks that apply to every spoken ghost line."""
    results = []
    ghost_id = params.get("ghostId", "?")
    text = str(params.get("text", ""))
    results.append(("PASS" if text else "FAIL", f"{ghost_id}: has text"))
    n = words(text)
    results.append(("PASS" if n <= MAX_WORDS else "FAIL", f"{ghost_id}: {n} words (max {MAX_WORDS})"))
    blocked = [w for w in BLOCKED if w in text.lower()]
    results.append(("FAIL" if blocked else "PASS", f"{ghost_id}: clean for a livestream {blocked or ''}".strip()))
    emotion = params.get("emotion")
    if emotion not in emotions:
        results.append(("FAIL", f"{ghost_id}: emotion {emotion!r} is not in contracts/emotions.json"))
    elif ghost_id in allowed and emotion not in allowed[ghost_id]:
        results.append(("FAIL", f"{ghost_id}: emotion {emotion!r} is not in its allowedEmotions"))
    else:
        results.append(("PASS", f"{ghost_id}: emotion {emotion}"))
    if params.get("asks") and not text.rstrip().endswith("?"):
        results.append(("WARN", f"{ghost_id}: asks a question but the text does not end with '?'"))
    return results


def evaluate(scene: str, commands: list[dict], ctx: dict) -> list[tuple[str, str]]:
    emotions = ctx["emotions"]
    allowed = {g["id"]: g.get("allowedEmotions", []) for g in ctx["registry"]}
    expected = ctx["ghost_count"]
    talks = talk_commands(commands)
    results: list[tuple[str, str]] = []
    if scene == "summon":
        ids = {c["params"].get("ghostId") for c in appear_commands(commands)}
        results.append(("PASS" if len(ids) >= expected else "FAIL", f"{len(ids)} of {expected} ghosts appeared"))
        for command in appear_commands(commands):
            p = command["params"]
            ok = p.get("name") and p.get("imageUrl")
            results.append(("PASS" if ok else "FAIL", f"{p.get('ghostId', '?')}: appear has name and imageUrl"))
        ctx["ghost_ids"] = sorted(i for i in ids if i)
    elif scene == "introduce":
        by_ghost = {c["params"].get("ghostId"): c["params"] for c in talks}
        wanted = ctx.get("ghost_ids") or sorted(by_ghost)
        results.append(
            (
                "PASS" if len(by_ghost) >= expected else "FAIL",
                f"{len(by_ghost)} of {expected} ghosts introduced themselves",
            )
        )
        for ghost_id in wanted:
            if ghost_id in by_ghost:
                results.extend(check_line(by_ghost[ghost_id], emotions, allowed))
            else:
                results.append(("FAIL", f"{ghost_id}: no introduction"))
        spoken = {c["params"].get("ghostId") for c in talks if c["params"].get("audioUrl")}
        missing = [g for g in wanted if g not in spoken]
        results.append(("PASS" if not missing else "WARN", f"voice for every ghost (missing: {missing or 'none'})"))
    elif scene in ASK_SCENES:
        ids = {c["params"].get("ghostId") for c in talks}
        results.append(("PASS" if len(ids) == 1 else "FAIL", f"exactly one ghost answered (got {len(ids)})"))
        for command in talks[-1:]:
            results.extend(check_line(command["params"], emotions, allowed))
            known = ctx.get("ghost_ids")
            if known and command["params"].get("ghostId") not in known:
                results.append(("FAIL", "the answering ghost was never summoned"))
        results.append(("PASS" if any_asks(commands) else "WARN", "the ghost asked a question back"))
        results.append(
            (
                "PASS" if question_is_last(commands) else "FAIL",
                "a question is the last ghost line, so the answer wakes the agent",
            )
        )
        said = " ".join(str(c["params"].get("text", "")) for c in talks).lower()
        has_aws = any(term in said for term in AWS_TERMS)
        results.append(("PASS" if has_aws else "WARN", "an AWS joke worked in (the ghosts know they are at re:Invent)"))
    elif scene == "answer":
        results.append(("PASS" if 1 <= len(talks) <= 3 else "FAIL", f"{len(talks)} ghost lines (expected 1 to 3)"))
        for command in talks:
            results.extend(check_line(command["params"], emotions, allowed))
        order = [c["params"].get("ghostId") for c in talks]
        repeats = any(a == b for a, b in zip(order, order[1:], strict=False))
        results.append(("WARN" if repeats else "PASS", f"ghosts took turns: {' then '.join(map(str, order))}"))
        results.append(
            (
                "PASS" if question_is_last(commands) else "FAIL",
                "a question is the last ghost line, so the answer wakes the agent",
            )
        )
    elif scene == "decline":
        results.append(("PASS" if 1 <= len(talks) <= 2 else "FAIL", f"{len(talks)} ghost lines (expected 1 or 2)"))
        for command in talks:
            results.extend(check_line(command["params"], emotions, allowed))
        results.append(("FAIL" if any_asks(commands) else "PASS", "no ghost asked again after being declined"))
    if talks:
        results.append(("FAIL" if repeated_line(commands) else "PASS", "no ghost repeated a line"))
    for command in talks:
        p = command["params"]
        print(f'    {p.get("ghostId", "?")} [{p.get("emotion")}]: "{p.get("text", "")}"')
    return results


def enough(scene: str, commands: list[dict], ctx: dict) -> bool:
    if scene == "summon":
        return len({c["params"].get("ghostId") for c in appear_commands(commands)}) >= ctx["ghost_count"]
    if scene == "introduce":
        return len({c["params"].get("ghostId") for c in talk_commands(commands)}) >= ctx["ghost_count"]
    return bool(talk_commands(commands))


def run_scene(api: str, scene: dict, ctx: dict, args: argparse.Namespace) -> tuple[list[tuple[str, str]], list[dict]]:
    name = scene["name"]
    print(f'\n== Scene "{name}": presenter says: "{scene["line"]}"')
    since = now_ms()
    started = time.time()
    try:
        response = post_json(f"{api}/events", bee_payload(scene["line"]), timeout=args.timeout)
    except (urllib.error.URLError, TimeoutError, ValueError) as err:
        return [("FAIL", f"posting the line failed: {err} (the API call may have hit the 30 s limit)")], []
    results: list[tuple[str, str]] = []
    if response.get("reply") is None and not response.get("queued"):
        if name in REPLY_SCENES and not ctx["awaiting"]:
            return [("WARN", "no ghost question was open, so this line correctly did not reach the agent")], []
        if name in REPLY_SCENES:
            hint = "a ghost asked a question but the reply never reached the agent: open a reply window after it asks"
        else:
            hint = "the line did not wake the agent: set the Lambda WAKE_PHRASE to a word that all the lines contain"
        results.append(("FAIL", hint))
    deadline = time.time() + args.wait
    commands: list[dict] = []
    while time.time() < deadline:
        commands = fetch(api, since, args.device)
        if enough(name, commands, ctx):
            time.sleep(args.grace)  # let stragglers arrive, so "exactly one ghost" is a fair check
            commands = fetch(api, since, args.device)
            break
        time.sleep(args.poll)
    print(f"    {len(commands)} commands for {args.device} in {time.time() - started:.1f} s")
    return results + evaluate(name, commands, ctx), commands


def cmd_live(args: argparse.Namespace) -> int:
    registry = load_registry()
    ctx = {
        "emotions": load_emotions(),
        "registry": registry,
        "ghost_count": len(registry) or DEFAULT_GHOST_COUNT,
        "ghost_ids": [],
        "awaiting": False,
    }
    failures = 0
    for scene in SCENES:
        if args.scene not in ("all", scene["name"]):
            continue
        if args.line and scene["name"] == "question":
            scene = {**scene, "line": args.line}
        if args.step:
            input("press Enter when the presenter is ready... ")
        results, commands = run_scene(args.api.rstrip("/"), scene, ctx, args)
        ctx["awaiting"] = any_asks(commands)
        for status, message in results:
            print(f"    [{status}] {message}")
        failures += sum(1 for status, _ in results if status == "FAIL")
    print(f"\n{'all scenes passed' if not failures else f'{failures} check(s) failed'}")
    return failures


# ---- puppet mode: queue scripted commands for the TV, no agent needed --------------------------


def scripted_commands(device: str, ghosts: list[dict], emotions: dict) -> list[tuple[str, list[dict]]]:
    """All the scenes as commands shaped like the contracts, with placeholder lines."""

    def command(action: str, params: dict) -> dict:
        return {"id": uuid.uuid4().hex, "deviceId": device, "action": action, "params": params, "ts": now_ms()}

    def pick(ghost: dict, wanted: str) -> str:
        allowed = ghost.get("allowedEmotions") or list(emotions)
        return wanted if wanted in allowed else ghost.get("defaultEmotion", "neutral")

    def talk(ghost: dict, emotion: str, text: str, asks: bool = False) -> dict:
        params = {
            "ghostId": ghost["id"],
            "name": ghost.get("name", ghost["id"]),
            "imageUrl": ghost.get("imageUrl", f"/ghosts/{ghost['id']}.png"),
            "state": "talk",
            "emotion": pick(ghost, emotion),
            "text": text,
        }
        if asks:
            params["asks"] = True
        return command("ghost", params)

    appear = [
        command(
            "ghost",
            {
                "ghostId": g["id"],
                "name": g.get("name", g["id"]),
                "imageUrl": g.get("imageUrl", f"/ghosts/{g['id']}.png"),
                "state": "appear",
                "emotion": pick(g, "neutral"),
            },
        )
        for g in ghosts
    ]
    intros = [
        talk(
            g,
            "smug",
            f"I am {g.get('name', g['id'])}. I have been here a long time, and I have opinions about the fridge.",
        )
        for g in ghosts
    ]
    first, second = ghosts[0], ghosts[len(ghosts) // 2]
    return [
        ("summon", appear),
        ("introduce", intros),
        (
            "question",
            [
                talk(
                    first,
                    "delighted",
                    "Snacks, plus a Bedrock token budget so I live forever. Who is paying for the snacks?",
                    asks=True,
                )
            ],
        ),
        (
            "answer",
            [
                talk(first, "smug", "A team dinner! I hope someone is bringing a very large cake."),
                talk(second, "indignant", "I have not been fed since the nineteenth century, and nobody asked me."),
            ],
        ),
        ("question2", [talk(second, "smug", "Obviously me. Do you have a mirror I can avoid?", asks=True)]),
        ("decline", [talk(first, "flustered", "Fair enough. You ask the questions, we will haunt politely.")]),
    ]


def cmd_puppet(args: argparse.Namespace) -> int:
    ghosts = load_registry() or PLACEHOLDER_GHOSTS
    scenes = scripted_commands(args.device, ghosts, load_emotions())
    table = None
    if not args.dry_run:
        try:
            import boto3  # only this mode needs it
        except ImportError:
            print("puppet mode needs boto3: pip install boto3 (or use --dry-run)")
            return 2
        table = boto3.resource("dynamodb").Table(args.table)
    for name, commands in scenes:
        print(f"== {name}")
        for command in commands:
            command["ts"] = now_ms()
            print("  ", json.dumps({k: command[k] for k in ("action", "params")}))
            if table is not None:
                sk = f"{command['ts']:013d}#{command['id'][:8]}"
                ttl = int(time.time()) + 3600
                item = json.loads(json.dumps(command), parse_float=Decimal)
                table.put_item(Item={"pk": f"commands#{args.device}", "sk": sk, "ttl": ttl, **item})
                timeline = {"pk": "timeline", "sk": sk, "deviceId": args.device, "kind": f"command.{command['action']}"}
                table.put_item(
                    Item={**timeline, "source": "conductor", "data": item["params"], "ts": command["ts"], "ttl": ttl}
                )
            time.sleep(args.pace)
    return 0


# ---- selftest: a fake API on localhost ---------------------------------------------------------


def make_fake_api(ghosts: list[dict], wake: str, broken: bool) -> HTTPServer:
    """A stand-in for POST/GET /events that answers like a correct agent (or a deliberately broken one)."""
    timeline: list[dict] = []
    state = {"awaiting": False}

    def add(action: str, params: dict) -> None:
        sk = f"{now_ms():013d}#{len(timeline):03d}"
        timeline.append(
            {"pk": "timeline", "sk": sk, "deviceId": "firetv-1", "kind": f"command.{action}", "data": params}
        )

    def base(g: dict) -> dict:
        return {"ghostId": g["id"], "name": g["name"], "imageUrl": f"/ghosts/{g['id']}.png"}

    def say(g: dict, text: str, emotion: str, asks: bool = False) -> None:
        params = {
            **base(g),
            "state": "talk",
            "emotion": emotion,
            "text": text,
            "audioUrl": "https://example.invalid/a.mp3",
        }
        if asks:
            params["asks"] = True
        add("ghost", params)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args) -> None:  # keep the test output quiet
            pass

        def _send(self, body: dict) -> None:
            data = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self) -> None:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            text = body["data"]["utterance"]["text"].lower()
            was_awaiting, state["awaiting"] = state["awaiting"], False
            if wake not in text and not was_awaiting:
                return self._send({"ok": True, "reply": None})
            if "call upon" in text:
                for g in ghosts:
                    add("ghost", {**base(g), "state": "appear", "emotion": "neutral"})
            elif "introduce" in text:
                for g in ghosts:
                    say(g, f"I am {g['name']}. Do mind the fridge.", g["defaultEmotion"])
            elif "not answering" in text:
                say(ghosts[0], "Fair enough. You ask, we haunt.", "flustered")
                if broken:  # a broken agent keeps asking after being declined
                    say(ghosts[1], "But why will you not tell us?", "smug", asks=True)
            elif was_awaiting:
                say(ghosts[0], "A dinner! I hope there is cake.", "smug")
                say(ghosts[1], "Nobody has fed me since 1890.", "indignant")
            else:
                say(ghosts[0], "Snacks, or Bedrock tokens. Who is paying for the snacks?", "delighted", asks=True)
                state["awaiting"] = True
                if broken:  # a broken agent lets a second ghost answer the same question
                    say(ghosts[1], "I disagree entirely.", "indignant")
            self._send({"ok": True, "reply": None, "queued": True})  # like the real handler: the agent runs async

        def do_GET(self) -> None:
            since = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("since", ["0"])[0].zfill(13)
            self._send({"events": [e for e in reversed(timeline) if e["sk"] > since]})

    return HTTPServer(("127.0.0.1", 0), Handler)


def run_selftest(broken: bool = False) -> int:
    """Run the live checks against a fake API. Returns the number of failed checks."""
    emotions = load_emotions()
    ghosts = [{**g, "allowedEmotions": list(emotions)} for g in PLACEHOLDER_GHOSTS]
    server = make_fake_api(ghosts, wake="ghost", broken=broken)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        args = argparse.Namespace(
            api=f"http://127.0.0.1:{server.server_address[1]}",
            device="firetv-1",
            scene="all",
            line=None,
            step=False,
            timeout=10,
            wait=5,
            poll=0.05,
            grace=0.1,
        )
        return cmd_live(args)
    finally:
        server.shutdown()


# ---- command line ------------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    live = sub.add_parser("live", help="post the presenter lines to the real API and check the result")
    live.add_argument("--api", required=True, help="the ApiUrl from `agentcore status`")
    live.add_argument("--device", default="firetv-1")
    live.add_argument("--scene", default="all", choices=["all", *[s["name"] for s in SCENES]])
    live.add_argument("--line", help="replace the question the presenter asks in the question scene")
    live.add_argument("--step", action="store_true", help="wait for Enter before each scene, like a rehearsal")
    live.add_argument("--timeout", type=float, default=60, help="seconds to wait for the POST (the API limit is 30)")
    live.add_argument("--wait", type=float, default=30, help="seconds to wait for the commands to appear")
    live.add_argument("--poll", type=float, default=1.0)
    live.add_argument("--grace", type=float, default=2.0)
    puppet = sub.add_parser("puppet", help="queue scripted commands for the TV, with no agent")
    puppet.add_argument("--table", help="the DynamoDB table name from the stack outputs")
    puppet.add_argument("--device", default="firetv-2", help="a test device, so the real TV is untouched")
    puppet.add_argument("--pace", type=float, default=1.5, help="seconds between commands")
    puppet.add_argument("--dry-run", action="store_true", help="print the commands and queue nothing")
    sub.add_parser("selftest", help="check the conductor itself against a fake API")
    args = parser.parse_args()
    if args.mode == "live":
        return 1 if cmd_live(args) else 0
    if args.mode == "puppet":
        if not args.dry_run and not args.table:
            parser.error("puppet needs --table, or --dry-run")
        return cmd_puppet(args)
    failures = run_selftest()
    print("\nnegative check: a broken agent (extra answers, asking again after a decline) must be caught")
    caught = run_selftest(broken=True)
    print(f"\nselftest: correct agent {failures} failures (want 0), broken agent {caught} failures (want more than 0)")
    return 0 if failures == 0 and caught > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
