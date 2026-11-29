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


def _agent_client():
    global _agentcore
    if _agentcore is None:
        _agentcore = boto3.client("bedrock-agentcore")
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
WAKE_PHRASE = os.environ.get("WAKE_PHRASE", "spirits").lower()


def from_bee(body: dict) -> dict | None:
    """Turn a raw `bee stream --webhook-endpoint` event into a kit event, or None if it isn't one.

    Accepts the event itself ({"utterance": ...}) or wrapped ({"type": "new-utterance", "data": {...}}).
    Only lines that contain the wake phrase wake the agent; the rest are just stored.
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
    if WAKE_PHRASE and WAKE_PHRASE in text.lower():
        out["askAgent"] = True
        out["prompt"] = f'Someone near the Bee said: "{text}". Answer as the right ghost and show it on firetv-1.'
    return out


def post_event(body: dict) -> dict:
    body = from_bee(body) or body
    item = record_event(body.get("deviceId", ""), body.get("kind", "event"), body.get("data") or {})
    reply = None
    if body.get("askAgent"):
        prompt = (
            body.get("prompt")
            or f"Device {item['deviceId']} reported {item['kind']}: {json.dumps(body.get('data') or {})}"
        )
        reply = ask_agent(prompt, actor_id=item["deviceId"])
        record_event(item["deviceId"], "agent.reply", {"text": reply}, source="agent")
    return _response(202, {"ok": True, "sk": item["sk"], "reply": reply})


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
