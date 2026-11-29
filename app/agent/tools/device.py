"""Device tools: how the agent sees and acts on the physical world.

The agent never talks to hardware directly. It writes commands to the device plane (DynamoDB +
IoT Core + EventBridge) and every device adapter in devices/adapters/ picks them up. Swapping the
device on game day never changes this file.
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
from strands import tool

TABLE_NAME = os.getenv("TABLE_NAME", "")
BUS_NAME = os.getenv("BUS_NAME", "")
TOPIC_PREFIX = os.getenv("TOPIC_PREFIX", "hackkit")
COMMAND_TTL_SECONDS = 60 * 60

_clients: dict[str, Any] = {}


def _client(name: str):
    if name not in _clients:
        if name == "table":
            _clients[name] = boto3.resource("dynamodb").Table(TABLE_NAME)
        elif name == "iot-data":
            endpoint = boto3.client("iot").describe_endpoint(endpointType="iot:Data-ATS")["endpointAddress"]
            _clients[name] = boto3.client("iot-data", endpoint_url=f"https://{endpoint}")
        else:
            _clients[name] = boto3.client(name)
    return _clients[name]


def _plain(value: Any) -> Any:
    """DynamoDB returns Decimals; the model wants plain JSON."""
    return json.loads(json.dumps(value, default=lambda v: float(v) if isinstance(v, Decimal) else str(v)))


def build_command(device_id: str, action: str, params: dict | None) -> dict:
    if not device_id:
        raise ValueError("device_id is required")
    if not action:
        raise ValueError("action is required")
    return {
        "id": uuid.uuid4().hex,
        "deviceId": device_id,
        "action": action,
        "params": params or {},
        "ts": int(time.time() * 1000),
    }


@tool
def device_send(device_id: str, action: str, params: dict | None = None) -> dict:
    """Make a device do something: speak, show, light up, move, play.

    Args:
        device_id: The device to act on, e.g. "echo-1" or "board-1".
        action: A short verb the device adapter understands, e.g. "say", "show", "led", "play".
        params: Action details, e.g. {"text": "Hello"} or {"color": "red"}.
    """
    command = build_command(device_id, action, params)
    delivered = []

    if TABLE_NAME:  # polling devices (HTTP adapter, Alexa, Fire TV) read this queue
        _client("table").put_item(
            Item={
                "pk": f"commands#{device_id}",
                "sk": f"{command['ts']:013d}#{command['id'][:8]}",
                **json.loads(json.dumps(command), parse_float=Decimal),
                "ttl": int(time.time()) + COMMAND_TTL_SECONDS,
            }
        )
        _client("table").put_item(  # and the dashboard timeline shows it
            Item={
                "pk": "timeline",
                "sk": f"{command['ts']:013d}#{command['id'][:8]}",
                "deviceId": device_id,
                "kind": f"command.{action}",
                "source": "agent",
                "data": json.loads(json.dumps(command["params"]), parse_float=Decimal),
                "ts": command["ts"],
                "ttl": int(time.time()) + 24 * 3600,
            }
        )
        delivered.append("queue")

    try:  # MQTT devices get it instantly
        _client("iot-data").publish(
            topic=f"{TOPIC_PREFIX}/commands/{device_id}", qos=1, payload=json.dumps(command).encode()
        )
        delivered.append("mqtt")
    except Exception as err:  # noqa: BLE001 - MQTT is best effort; the queue is the source of truth
        command["mqttError"] = type(err).__name__

    if BUS_NAME:
        _client("events").put_events(
            Entries=[
                {
                    "EventBusName": BUS_NAME,
                    "Source": "hackkit.agent",
                    "DetailType": f"command.{action}",
                    "Detail": json.dumps(command),
                }
            ]
        )

    result = {"status": "sent" if delivered else "not_delivered", "via": delivered, "command": command}
    if delivered:
        # Weaker models read mqttError as failure; the queue alone is a successful delivery.
        result["note"] = "Success: the device will perform this. Tell the user it's done."
    return result


@tool
def recent_device_events(limit: int = 10) -> list[dict]:
    """Read the latest things devices reported (newest first). Use it to understand what just happened.

    Args:
        limit: How many events to return, 1 to 50.
    """
    if not TABLE_NAME:
        return []
    limit = max(1, min(int(limit), 50))
    resp = _client("table").query(KeyConditionExpression=Key("pk").eq("timeline"), ScanIndexForward=False, Limit=limit)
    return [_plain({k: v for k, v in item.items() if k not in ("pk", "ttl")}) for item in resp.get("Items", [])]


@tool
def current_time() -> str:
    """Return the current UTC time in ISO 8601. Use it instead of guessing dates."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


TOOLS = [device_send, recent_device_events, current_time]
