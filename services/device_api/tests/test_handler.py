import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import handler  # noqa: E402


class FakeTable:
    def __init__(self):
        self.items = []
        self.deleted = []

    def put_item(self, Item):  # noqa: N803
        self.items.append(Item)

    def query(self, **_kwargs):
        return {"Items": list(self.items)}

    def delete_item(self, Key):  # noqa: N803
        self.deleted.append(Key)


class FakeBus:
    def __init__(self):
        self.entries = []

    def put_events(self, Entries):  # noqa: N803
        self.entries.extend(Entries)


@pytest.fixture
def fakes(monkeypatch):
    table, bus = FakeTable(), FakeBus()
    monkeypatch.setattr(handler, "_table", table)
    monkeypatch.setattr(handler, "_events", bus)
    monkeypatch.setattr(handler, "BUS_NAME", "bus")
    return table, bus


def http(route, body=None, params=None):
    return {
        "routeKey": route,
        "requestContext": {},
        "body": json.dumps(body) if body is not None else None,
        "queryStringParameters": params,
    }


def test_post_event_stores_and_publishes(fakes):
    table, bus = fakes
    resp = handler.handler(http("POST /events", {"deviceId": "echo-1", "kind": "button", "data": {"n": 1.5}}), None)
    assert resp["statusCode"] == 202
    assert table.items[0]["deviceId"] == "echo-1"
    assert bus.entries[0]["DetailType"] == "button"


def test_post_event_requires_device(fakes):
    resp = handler.handler(http("POST /events", {"kind": "x"}), None)
    assert resp["statusCode"] == 400


def test_post_event_can_ask_agent(fakes, monkeypatch):
    table, _ = fakes
    monkeypatch.setattr(handler, "ask_agent", lambda prompt, actor_id, session_id=None: f"ack {actor_id}")
    resp = handler.handler(http("POST /events", {"deviceId": "cam-1", "kind": "motion", "askAgent": True}), None)
    assert json.loads(resp["body"])["reply"] == "ack cam-1"
    assert [i["kind"] for i in table.items] == ["motion", "agent.reply"]


def test_device_prompt_names_the_device(fakes, monkeypatch):
    seen = {}
    monkeypatch.setattr(handler, "ask_agent", lambda prompt, actor_id, session_id=None: seen.setdefault("p", prompt))
    body = {"deviceId": "laptop-1", "kind": "user.said", "askAgent": True, "prompt": "turn the light green"}
    handler.handler(http("POST /events", body), None)
    assert '"laptop-1"' in seen["p"] and "turn the light green" in seen["p"]


def test_get_commands_delivers_once(fakes):
    table, _ = fakes
    table.items.append({"pk": "commands#tv-1", "sk": "1", "action": "say"})
    resp = handler.handler(http("GET /commands", params={"deviceId": "tv-1"}), None)
    assert json.loads(resp["body"])["commands"][0]["action"] == "say"
    assert table.deleted == [{"pk": "commands#tv-1", "sk": "1"}]


def test_get_commands_needs_device(fakes):
    assert handler.handler(http("GET /commands", params={}), None)["statusCode"] == 400


def test_ask_validates_prompt(fakes):
    assert handler.handler(http("POST /ask", {"prompt": " "}), None)["statusCode"] == 400


def test_iot_rule_invocation(fakes):
    table, _ = fakes
    assert handler.handler({"deviceId": "board-1", "kind": "temp", "data": {"c": 21}}, None) == {"ok": True}
    assert table.items[0]["kind"] == "temp"


def test_unknown_route(fakes):
    assert handler.handler(http("DELETE /x"), None)["statusCode"] == 404


def test_extract_text_from_sse_stream():
    raw = "\n".join(
        [
            'data: {"event": {"contentBlockDelta": {"delta": {"text": "Hel"}}}}',
            'data: {"event": {"contentBlockDelta": {"delta": {"text": "lo"}}}}',
            'data: {"event": {"messageStop": {}}}',
        ]
    )
    assert handler.extract_text(raw) == "Hello"


def test_extract_text_falls_back_to_json():
    assert handler.extract_text('{"text": "hi"}') == "hi"
