import json

import pytest
from tools import device


class FakeTable:
    def __init__(self):
        self.items = []

    def put_item(self, Item):  # noqa: N803 - boto3 signature
        self.items.append(Item)

    def query(self, **_kwargs):
        return {"Items": list(reversed(self.items))}


class FakeIotData:
    def __init__(self, fail=False):
        self.published = []
        self.fail = fail

    def publish(self, topic, qos, payload):
        if self.fail:
            raise ConnectionError("no endpoint")
        self.published.append((topic, json.loads(payload)))


class FakeEvents:
    def __init__(self):
        self.entries = []

    def put_events(self, Entries):  # noqa: N803
        self.entries.extend(Entries)


@pytest.fixture
def fakes(monkeypatch):
    table, iot, bus = FakeTable(), FakeIotData(), FakeEvents()
    monkeypatch.setattr(device, "TABLE_NAME", "events")
    monkeypatch.setattr(device, "BUS_NAME", "bus")
    monkeypatch.setattr(device, "_clients", {"table": table, "iot-data": iot, "events": bus})
    return table, iot, bus


def test_build_command_requires_device_and_action():
    with pytest.raises(ValueError):
        device.build_command("", "say", None)
    with pytest.raises(ValueError):
        device.build_command("echo-1", "", None)


def test_device_send_queues_publishes_and_emits(fakes):
    table, iot, bus = fakes
    result = device.device_send._tool_func("echo-1", "say", {"text": "hi"})

    assert result["status"] == "sent"
    assert result["via"] == ["queue", "mqtt"]
    assert {item["pk"] for item in table.items} == {"commands#echo-1", "timeline"}
    assert iot.published[0][0] == "hackkit/commands/echo-1"
    assert iot.published[0][1]["params"] == {"text": "hi"}
    assert bus.entries[0]["DetailType"] == "command.say"


def test_device_send_survives_mqtt_failure(fakes, monkeypatch):
    table, _iot, _bus = fakes
    device._clients["iot-data"] = FakeIotData(fail=True)
    result = device.device_send._tool_func("board-1", "led", {"color": "red"})

    assert result["via"] == ["queue"]
    assert result["command"]["mqttError"] == "ConnectionError"
    assert result["status"] == "sent"
    assert result["note"].startswith("Success")
    assert any(item["pk"] == "commands#board-1" for item in table.items)


def test_recent_events_strips_internal_keys(fakes):
    table, _, _ = fakes
    table.items.append({"pk": "timeline", "sk": "1", "ttl": 9, "kind": "x", "deviceId": "d"})
    events = device.recent_device_events._tool_func(5)
    assert events == [{"sk": "1", "kind": "x", "deviceId": "d"}]


def test_tools_are_registered_with_the_agent():
    from tools import ALL_TOOLS

    names = {t.tool_name for t in ALL_TOOLS}
    assert {"device_send", "recent_device_events", "current_time"} <= names
