"""Device API: the one door every device uses to reach the agent.

Routes (HTTP API v2 payloads), plus direct invocation from the IoT Core topic rule:
    POST /events    a device reports something       -> stored, published to EventBridge
    GET  /events    the dashboard polls the timeline  -> newest first
    GET  /commands  a polling device asks for work    -> pending commands for ?deviceId=
    POST /ask       send a prompt to the agent        -> agent reply (also stored as events)
"""

from __future__ import annotations

import json
import os
import time
import uuid
from decimal import Decimal
from typing import Any

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

TABLE_NAME = os.environ.get("TABLE_NAME", "")
BUS_NAME = os.environ.get("BUS_NAME", "")
AGENT_RUNTIME_ARN = os.environ.get("AGENT_RUNTIME_ARN", "")
EVENT_TTL_SECONDS = 60 * 60 * 24  # events only need to live for the demo day
MAX_BODY_BYTES = 256 * 1024

_table = None
_events = None
_agentcore = None


def _tbl():
    global _table
    if _table is None:
        _table = boto3.resource("dynamodb").Table(TABLE_NAME)
    return _table


def _bus():
    global _events
    if _events is None:
        _events = boto3.client("events")
    return _events


# A ghost turn (several lines, each with Polly) or a runtime restarting after a deploy can take over a minute,
# longer than boto's default 60 s read timeout. Wait up to 110 s, inside the Lambda's 120 s. No retries: a
# retried call would run the turn twice and the ghosts would repeat themselves.
AGENT_READ_TIMEOUT_SECONDS = int(os.environ.get("AGENT_READ_TIMEOUT_SECONDS", "110"))


def _agent_client():
    global _agentcore
    if _agentcore is None:
        from botocore.config import Config  # noqa: PLC0415

        _agentcore = boto3.client(
            "bedrock-agentcore",
            config=Config(
                read_timeout=AGENT_READ_TIMEOUT_SECONDS,
                connect_timeout=10,
                retries={"total_max_attempts": 1},
            ),
        )
    return _agentcore


# ---- helpers -----------------------------------------------------------------------------------


def _response(status: int, body: Any) -> dict:
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body, default=_json_default),
    }


def _json_default(value: Any):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    raise TypeError(f"not serializable: {type(value).__name__}")


def _now_ms() -> int:
    return int(time.time() * 1000)


def _parse_body(event: dict) -> dict:
    raw = event.get("body") or "{}"
    if len(raw) > MAX_BODY_BYTES:
        raise ValueError("body too large")
    if event.get("isBase64Encoded"):
        import base64

        raw = base64.b64decode(raw).decode("utf-8")
    body = json.loads(raw)
    if not isinstance(body, dict):
        raise ValueError("body must be a JSON object")
    return body


def record_event(device_id: str, kind: str, data: dict, source: str = "device") -> dict:
    """Store an event and fan it out on the bus. Used by every route."""
    if not device_id or not isinstance(device_id, str):
        raise ValueError("deviceId is required")
    ts = _now_ms()
    item = {
        "pk": "timeline",
        "sk": f"{ts:013d}#{uuid.uuid4().hex[:8]}",
        "deviceId": device_id,
        "kind": kind,
        "source": source,
        "data": json.loads(json.dumps(data), parse_float=Decimal),
        "ts": ts,
        "ttl": int(time.time()) + EVENT_TTL_SECONDS,
    }
    _tbl().put_item(Item=item)
    if BUS_NAME:
        _bus().put_events(
            Entries=[
                {
                    "EventBusName": BUS_NAME,
                    "Source": f"hackkit.{source}",
                    "DetailType": kind,
                    "Detail": json.dumps({"deviceId": device_id, "data": data}),
                }
            ]
        )
    return item


def ask_agent(prompt: str, actor_id: str, session_id: str | None = None) -> str:
    """Invoke the agent on AgentCore Runtime and return its text reply."""
    if not AGENT_RUNTIME_ARN:
        raise RuntimeError("AGENT_RUNTIME_ARN is not configured")
    session_id = session_id or f"session-{actor_id}-{uuid.uuid4().hex}"  # min length 33
    resp = _agent_client().invoke_agent_runtime(
        agentRuntimeArn=AGENT_RUNTIME_ARN,
        runtimeSessionId=session_id[:100].ljust(33, "0"),
        payload=json.dumps({"prompt": prompt, "actorId": actor_id}).encode(),
    )
    return extract_text(resp["response"].read().decode("utf-8", errors="replace"))


def extract_text(raw: str) -> str:
    """Pull plain text out of the agent's streamed (SSE) or JSON response."""
    parts: list[str] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        try:
            evt = json.loads(line[5:].strip())
        except json.JSONDecodeError:
            continue
        delta = (((evt or {}).get("event") or {}).get("contentBlockDelta") or {}).get("delta") or {}
        if "text" in delta:
            parts.append(delta["text"])
    if parts:
        return "".join(parts)
    try:
        body = json.loads(raw)
        if isinstance(body, dict):
            return str(body.get("text") or body.get("result") or body)
    except json.JSONDecodeError:
        pass
    return raw


# ---- routes ------------------------------------------------------------------------------------


BEE_DEVICE_ID = os.environ.get("BEE_DEVICE_ID", "bee-1")
# Comma-separated. "ghost" matches the presenter's lines in docs/demo-scenes.md ("ghosts"); "spirits" the fallback page.
WAKE_PHRASES = [w.strip().lower() for w in os.environ.get("WAKE_PHRASE", "ghost,spirits").split(",") if w.strip()]
# After a ghost asks the presenter something (a `ghost` command with asks=true), the next Bee line wakes the
# agent without a wake word, once, within this many seconds (scenes 4 and 6 in docs/demo-scenes.md).
REPLY_WINDOW_SECONDS = int(os.environ.get("REPLY_WINDOW_SECONDS", "45"))
# One agent session for every Bee line, so AgentCore Memory and the conversation carry across the whole demo.
DEMO_SESSION_ID = os.environ.get("DEMO_SESSION_ID", "ghost-channels-demo-session-0000000001")
# Set by Lambda itself. When present, POST /events hands agent calls to an async copy of this function and
# returns at once, so a slow multi-ghost reply is not cut off by the 30 s API Gateway limit.
SELF_FUNCTION_NAME = os.environ.get("AWS_LAMBDA_FUNCTION_NAME", "")
ASYNC_AGENT = os.environ.get("ASYNC_AGENT", "1") == "1"

_lambda_client = None


def _lambda():
    global _lambda_client
    if _lambda_client is None:
        _lambda_client = boto3.client("lambda")
    return _lambda_client


def has_wake_phrase(text: str) -> bool:
    lowered = text.lower()
    return any(w in lowered for w in WAKE_PHRASES)


def reply_window_open(now_ms: int | None = None) -> bool:
    """True if the newest ghost line asked the presenter something, recently, and no Bee line has answered it yet."""
    now_ms = now_ms or _now_ms()
    resp = _tbl().query(KeyConditionExpression=Key("pk").eq("timeline"), ScanIndexForward=False, Limit=30)
    items = [i for i in resp.get("Items", []) if i.get("pk", "timeline") == "timeline"]
    for item in sorted(items, key=lambda i: str(i.get("sk", "")), reverse=True):
        kind = item.get("kind")
        data = item.get("data") or {}
        if kind == "bee.utterance" and data.get("woke"):
            return False  # someone already answered since the last question
        if kind == "command.ghost":
            return bool(data.get("asks")) and now_ms - int(item.get("ts", 0)) <= REPLY_WINDOW_SECONDS * 1000
    return False


def from_bee(body: dict) -> dict | None:
    """Turn a raw `bee stream --webhook-endpoint` event into a kit event, or None if it isn't one.

    Accepts the event itself ({"utterance": ...}) or wrapped ({"type": "new-utterance", "data": {...}}).
    Lines with a wake phrase wake the agent. So does the first line after a ghost asked a question (the reply
    window). Everything else is just stored.
    """
    inner = body.get("data") if isinstance(body.get("data"), dict) and "utterance" in body["data"] else body
    utterance = inner.get("utterance")
    if not isinstance(utterance, dict):
        return None
    text = str(utterance.get("text") or "").strip()
    out = {
        "deviceId": BEE_DEVICE_ID,
        "kind": "bee.utterance",
        "data": {
            "text": text,
            "speaker": utterance.get("speaker"),
            "conversationId": inner.get("conversation_uuid"),
        },
    }
    out["sessionId"] = DEMO_SESSION_ID
    if text and has_wake_phrase(text):
        out["askAgent"] = True
        out["prompt"] = f'Someone near the Bee said: "{text}". Answer as the right ghost and show it on firetv-1.'
    elif text and reply_window_open():
        out["askAgent"] = True
        out["prompt"] = (
            f'The presenter answered the ghost\'s question: "{text}". '
            "React as that ghost (another ghost may join in) and show it on firetv-1."
        )
    if out.get("askAgent"):
        out["data"]["woke"] = True  # closes the reply window: this line answered it
    return out


def run_agent(prompt: str, actor_id: str, session_id: str | None) -> str:
    """Call the agent and put its reply (or the error) on the timeline."""
    try:
        reply = ask_agent(prompt, actor_id=actor_id, session_id=session_id)
    except Exception as err:  # noqa: BLE001 - surface any failure on the dashboard instead of losing it
        record_event(actor_id, "agent.error", {"error": type(err).__name__, "message": str(err)[:300]}, source="agent")
        raise
    record_event(actor_id, "agent.reply", {"text": reply}, source="agent")
    return reply


# ---- one agent turn at a time per session ------------------------------------------------------
# Overlapping calls on one AgentCore session got it stuck (every later Bee line timed out). So while a turn is
# running for a session, a new line is saved as that session's *pending* line instead of starting a second call.
# Only the newest one is kept, so a burst of lines becomes one turn. The turn that holds the lock runs it when it
# finishes. The lock expires on its own after TURN_LOCK_SECONDS, so a crashed turn can never wedge the session.
TURN_LOCK_SECONDS = int(os.environ.get("TURN_LOCK_SECONDS", "120"))


def try_start_turn(session_id: str, now_s: int | None = None) -> bool:
    """Take the session's turn lock. False if another turn holds it and has not expired."""
    now_s = now_s or int(time.time())
    try:
        _tbl().put_item(
            Item={"pk": "agentlock", "sk": session_id, "expiresAt": now_s + TURN_LOCK_SECONDS, "ttl": now_s + 3600},
            ConditionExpression="attribute_not_exists(pk) OR expiresAt < :now",
            ExpressionAttributeValues={":now": now_s},
        )
    except ClientError as err:
        if err.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
            return False
        raise
    return True


def refresh_turn(session_id: str) -> None:
    now_s = int(time.time())
    item = {"pk": "agentlock", "sk": session_id, "expiresAt": now_s + TURN_LOCK_SECONDS, "ttl": now_s + 3600}
    _tbl().put_item(Item=item)


def end_turn(session_id: str) -> None:
    _tbl().delete_item(Key={"pk": "agentlock", "sk": session_id})


def save_pending(session_id: str, job: dict) -> None:
    """Keep this line to run after the current turn. Replaces any older pending line."""
    item = {"pk": "agentpending", "sk": session_id, "job": json.dumps(job), "ttl": int(time.time()) + 600}
    _tbl().put_item(Item=item)


def take_pending(session_id: str) -> dict | None:
    resp = _tbl().delete_item(Key={"pk": "agentpending", "sk": session_id}, ReturnValues="ALL_OLD")
    job = (resp or {}).get("Attributes", {}).get("job")
    return json.loads(job) if job else None


def run_turns(job: dict) -> None:
    """Run this turn, then any line that arrived meanwhile, then release the session (the async copy's job)."""
    session_id = job.get("sessionId")
    while True:
        try:
            run_agent(job["prompt"], actor_id=job["actorId"], session_id=session_id)
        except Exception:  # noqa: BLE001, S110 - already on the timeline as agent.error; keep the session moving
            pass
        if not session_id:
            return
        following = take_pending(session_id)
        if following is None:
            end_turn(session_id)
            # A line saved between take_pending and end_turn would be stranded: if we can take the lock back, check.
            if not try_start_turn(session_id):
                return  # another turn started and owns any pending line
            following = take_pending(session_id)
            if following is None:
                end_turn(session_id)
                return
        refresh_turn(session_id)  # the next turn gets its own TURN_LOCK_SECONDS
        job = following


def post_event(body: dict) -> dict:
    body = from_bee(body) or body
    if body.get("deviceId") == BEE_DEVICE_ID:
        # Lines posted already shaped as kit events (the fallback page, curl, the conductor) join the same demo
        # session as raw Bee lines, so the ghosts remember the conversation whichever way the line arrived.
        body.setdefault("sessionId", DEMO_SESSION_ID)
        if body.get("askAgent"):
            body["data"] = {**(body.get("data") or {}), "woke": True}  # this line answered any open question
    item = record_event(body.get("deviceId", ""), body.get("kind", "event"), body.get("data") or {})
    reply = None
    queued = False
    waiting = False
    if body.get("askAgent"):
        prompt = (
            body.get("prompt")
            or f"Device {item['deviceId']} reported {item['kind']}: {json.dumps(body.get('data') or {})}"
        )
        session_id = body.get("sessionId")
        if ASYNC_AGENT and SELF_FUNCTION_NAME:
            job = {"prompt": prompt, "actorId": item["deviceId"], "sessionId": session_id}
            if session_id and not try_start_turn(session_id):
                save_pending(session_id, job)  # a turn is running: it runs this line next
                waiting = True
            else:
                payload = json.dumps({"asyncAsk": job}).encode()
                _lambda().invoke(FunctionName=SELF_FUNCTION_NAME, InvocationType="Event", Payload=payload)
            queued = True
        else:
            reply = run_agent(prompt, actor_id=item["deviceId"], session_id=session_id)
    return _response(202, {"ok": True, "sk": item["sk"], "reply": reply, "queued": queued, "waiting": waiting})


def get_events(params: dict) -> dict:
    since = str(params.get("since") or "0").zfill(13)
    limit = min(int(params.get("limit") or 50), 200)
    resp = _tbl().query(
        KeyConditionExpression=Key("pk").eq("timeline") & Key("sk").gt(since),
        ScanIndexForward=False,
        Limit=limit,
    )
    return _response(200, {"events": resp.get("Items", [])})


def get_commands(params: dict) -> dict:
    device_id = params.get("deviceId")
    if not device_id:
        return _response(400, {"error": "deviceId is required"})
    resp = _tbl().query(KeyConditionExpression=Key("pk").eq(f"commands#{device_id}"), Limit=20)
    items = resp.get("Items", [])
    for item in items:  # deliver once
        _tbl().delete_item(Key={"pk": item["pk"], "sk": item["sk"]})
    return _response(200, {"commands": items})


def post_ask(body: dict) -> dict:
    prompt = body.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        return _response(400, {"error": "prompt is required"})
    actor = str(body.get("actorId") or "dashboard")
    record_event(actor, "user.prompt", {"text": prompt}, source="user")
    reply = ask_agent(prompt, actor_id=actor, session_id=body.get("sessionId"))
    record_event(actor, "agent.reply", {"text": reply}, source="agent")
    return _response(200, {"reply": reply})


def handler(event: dict, context: Any) -> dict:
    # Our own async copy (from post_event): run the agent with no 30 s API Gateway limit.
    if "asyncAsk" in event:
        run_turns(event["asyncAsk"])
        return {"ok": True}

    # IoT Core topic rule invokes us with the MQTT payload directly.
    if "routeKey" not in event and "requestContext" not in event:
        device_id = event.pop("deviceId", "unknown")
        record_event(device_id, event.get("kind", "mqtt"), event.get("data", event))
        return {"ok": True}

    route = event.get("routeKey", "")
    params = event.get("queryStringParameters") or {}
    try:
        if route == "POST /events":
            return post_event(_parse_body(event))
        if route == "GET /events":
            return get_events(params)
        if route == "GET /commands":
            return get_commands(params)
        if route == "POST /ask":
            return post_ask(_parse_body(event))
        return _response(404, {"error": f"no route {route}"})
    except (ValueError, json.JSONDecodeError) as err:
        return _response(400, {"error": str(err)})
