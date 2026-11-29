"""Getting a message to the Fire TV: the WebSocket, plus the command queue as the polling fallback.

Every message goes to both with the SAME id, and the TV dedupes by id (docs/ws-contract.md).
The queue is the source of truth. The WebSocket is best effort, so it can fail without breaking the show.
"""

from __future__ import annotations

import json
import logging
import os
import time
from decimal import Decimal
from typing import Any, Protocol

from botocore.exceptions import BotoCoreError, ClientError

log = logging.getLogger(__name__)

QUEUE_TTL_SECONDS = 120  # the TV drops messages older than this anyway (see docs/ws-contract.md)
TIMELINE_TTL_SECONDS = 24 * 3600

PUBLISH_ERRORS = (BotoCoreError, ClientError, OSError)


class PublishError(RuntimeError):
    pass


class Publisher(Protocol):
    def publish(self, message: dict) -> str:
        """Send one message. Return a short name of where it went."""
        ...


class MemoryPublisher:
    """For tests and local runs."""

    def __init__(self) -> None:
        self.messages: list[dict] = []

    def publish(self, message: dict) -> str:
        self.messages.append(message)
        return "memory"


class LogPublisher:
    """When nothing is configured, at least show what would have been sent."""

    def publish(self, message: dict) -> str:
        log.info("ghost message: %s", json.dumps(message))
        return "log"


class QueuePublisher:
    """The DynamoDB command queue the TV polls, plus the dashboard timeline. Same tables as device_send."""

    def publish(self, message: dict) -> str:
        from tools import device  # noqa: PLC0415 - imported late to avoid a circular import

        if not device.TABLE_NAME:
            raise PublishError("TABLE_NAME is not set")
        table = device._client("table")
        item = json.loads(json.dumps(message), parse_float=Decimal)
        sk = f"{message['ts']:013d}#{message['id'][:8]}"
        now = int(time.time())
        table.put_item(Item={"pk": f"commands#{message['deviceId']}", "sk": sk, **item, "ttl": now + QUEUE_TTL_SECONDS})
        timeline = {"pk": "timeline", "sk": sk, "deviceId": message["deviceId"], "kind": f"command.{message['action']}"}
        table.put_item(
            Item={
                **timeline,
                "source": "agent",
                "data": item["params"],
                "ts": message["ts"],
                "ttl": now + TIMELINE_TTL_SECONDS,
            }
        )
        return "queue"


class WebSocketPublisher:
    """API Gateway WebSocket. Open connections are listed in the shared table:
    pk "ws#<deviceId>", sk "<connectionId>" (the $connect Lambda writes them, piece 2)."""

    def __init__(self, endpoint_url: str, api: Any = None) -> None:
        self.endpoint_url = endpoint_url
        self._api = api

    def _client(self) -> Any:
        if self._api is None:
            import boto3  # noqa: PLC0415

            self._api = boto3.client("apigatewaymanagementapi", endpoint_url=self.endpoint_url)
        return self._api

    @staticmethod
    def _table() -> Any:
        from tools import device  # noqa: PLC0415

        return device._client("table")

    def connections(self, device_id: str) -> list[str]:
        from boto3.dynamodb.conditions import Key  # noqa: PLC0415

        response = self._table().query(KeyConditionExpression=Key("pk").eq(f"ws#{device_id}"))
        return [item["sk"] for item in response.get("Items", [])]

    def publish(self, message: dict) -> str:
        api = self._client()
        data = json.dumps(message).encode()
        sent = 0
        for connection_id in self.connections(message["deviceId"]):
            try:
                api.post_to_connection(ConnectionId=connection_id, Data=data)
                sent += 1
            except ClientError as err:
                if err.response.get("Error", {}).get("Code") != "GoneException":
                    raise
                self._table().delete_item(Key={"pk": f"ws#{message['deviceId']}", "sk": connection_id})
        return f"websocket:{sent}"


class FanoutPublisher:
    """Send to every publisher. One failing is logged and skipped. All failing raises."""

    def __init__(self, publishers: list[Publisher]) -> None:
        self.publishers = publishers

    def publish(self, message: dict) -> str:
        sent, problems = [], []
        for publisher in self.publishers:
            try:
                sent.append(publisher.publish(message))
            except (PublishError, *PUBLISH_ERRORS) as err:
                problems.append(f"{type(publisher).__name__}: {err}")
                log.warning("publish failed: %s", problems[-1])
        if not sent:
            raise PublishError("; ".join(problems) or "no publishers configured")
        return ",".join(sent)


def default_publisher() -> Publisher:
    """The queue when TABLE_NAME is set, plus the WebSocket when WS_ENDPOINT is set. Logs only if neither."""
    publishers: list[Publisher] = []
    if os.getenv("TABLE_NAME"):
        publishers.append(QueuePublisher())
        endpoint = os.getenv("WS_ENDPOINT")
        if endpoint:
            publishers.append(WebSocketPublisher(endpoint))
    return FanoutPublisher(publishers) if publishers else LogPublisher()
