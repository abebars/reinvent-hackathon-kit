import json

import contract
import pytest
from botocore.exceptions import ClientError
from publish import (
    FanoutPublisher,
    LogPublisher,
    MemoryPublisher,
    PublishError,
    QueuePublisher,
    WebSocketPublisher,
    default_publisher,
)
from tools import device


class FakeTable:
    def __init__(self, connections=()):
        self.items = []
        self.deleted = []
        self.connections = list(connections)

    def put_item(self, Item):  # noqa: N803 - boto3 signature
        self.items.append(Item)

    def query(self, **_kwargs):
        return {"Items": [{"pk": "ws#firetv-1", "sk": c} for c in self.connections]}

    def delete_item(self, Key):  # noqa: N803
        self.deleted.append(Key)


class FakeApi:
    def __init__(self, gone=(), broken=False):
        self.sent = []
        self.gone = set(gone)
        self.broken = broken

    def post_to_connection(self, ConnectionId, Data):  # noqa: N803
        if ConnectionId in self.gone:
            raise ClientError({"Error": {"Code": "GoneException"}}, "PostToConnection")
        if self.broken:
            raise ClientError({"Error": {"Code": "ForbiddenException"}}, "PostToConnection")
        self.sent.append((ConnectionId, json.loads(Data)))


def _message():
    return contract.envelope("firetv-1", "clear", {})


@pytest.fixture
def table(monkeypatch):
    fake = FakeTable(connections=["conn-1", "conn-2"])
    monkeypatch.setattr(device, "TABLE_NAME", "events")
    monkeypatch.setattr(device, "_clients", {"table": fake})
    return fake


def test_the_queue_gets_the_message_and_the_timeline_gets_a_copy(table):
    message = _message()
    assert QueuePublisher().publish(message) == "queue"
    queue_item, timeline_item = table.items
    assert queue_item["pk"] == "commands#firetv-1"
    assert (queue_item["id"], queue_item["action"], queue_item["v"]) == (message["id"], "clear", 1)
    assert timeline_item["pk"] == "timeline"
    assert timeline_item["kind"] == "command.clear"
    assert timeline_item["sk"] == queue_item["sk"]


def test_a_ghost_message_leaves_what_the_handlers_reply_window_reads(table):
    """services/device_api/handler.py looks for kind 'command.ghost' with data.asks and an item ts."""
    params = contract.ghost_params("talk", "g", "smug", name="G", image_url="/g.png", text="Who pays?", asks=True)
    message = contract.envelope("firetv-1", "ghost", params)
    QueuePublisher().publish(message)
    timeline_item = table.items[1]
    assert timeline_item["kind"] == "command.ghost"
    assert timeline_item["data"]["asks"] is True
    assert int(timeline_item["ts"]) == message["ts"]


def test_the_queue_needs_a_table(monkeypatch):
    monkeypatch.setattr(device, "TABLE_NAME", "")
    with pytest.raises(PublishError):
        QueuePublisher().publish(_message())


def test_the_websocket_reaches_every_connection_with_the_same_message(table):
    api = FakeApi()
    message = _message()
    assert WebSocketPublisher("https://example.invalid", api=api).publish(message) == "websocket:2"
    assert [sent for _, sent in api.sent] == [message, message]


def test_a_gone_connection_is_forgotten(table):
    api = FakeApi(gone={"conn-1"})
    assert WebSocketPublisher("https://example.invalid", api=api).publish(_message()) == "websocket:1"
    assert table.deleted == [{"pk": "ws#firetv-1", "sk": "conn-1"}]


def test_other_websocket_errors_are_raised(table):
    with pytest.raises(ClientError):
        WebSocketPublisher("https://example.invalid", api=FakeApi(broken=True)).publish(_message())


def test_fanout_carries_on_when_one_publisher_fails():
    class Failing:
        def publish(self, message):
            raise PublishError("nope")

    good = MemoryPublisher()
    assert FanoutPublisher([Failing(), good]).publish(_message()) == "memory"
    assert len(good.messages) == 1


def test_fanout_raises_when_everything_fails():
    class Failing:
        def publish(self, message):
            raise OSError("down")

    with pytest.raises(PublishError):
        FanoutPublisher([Failing()]).publish(_message())


def test_the_default_publisher_follows_the_environment(monkeypatch):
    monkeypatch.delenv("TABLE_NAME", raising=False)
    assert isinstance(default_publisher(), LogPublisher)
    monkeypatch.setenv("TABLE_NAME", "events")
    monkeypatch.delenv("WS_ENDPOINT", raising=False)
    assert [type(p) for p in default_publisher().publishers] == [QueuePublisher]
    monkeypatch.setenv("WS_ENDPOINT", "https://example.invalid/stage")
    assert [type(p) for p in default_publisher().publishers] == [QueuePublisher, WebSocketPublisher]
