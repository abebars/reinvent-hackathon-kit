import json
import sys
from pathlib import Path

import pytest
from botocore.exceptions import ClientError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import handler  # noqa: E402


class FakeTable:
    """Enough of DynamoDB for the handler: puts replace by key, the turn-lock condition, delete with ALL_OLD."""

    def __init__(self):
        self.items = []
        self.deleted = []

    def _find(self, pk, sk):
        return next((i for i in self.items if i.get("pk") == pk and i.get("sk") == sk), None)

    def put_item(self, Item, ConditionExpression=None, ExpressionAttributeValues=None):  # noqa: N803
        existing = self._find(Item.get("pk"), Item.get("sk"))
        if ConditionExpression and existing and existing.get("expiresAt", 0) >= ExpressionAttributeValues[":now"]:
            raise ClientError({"Error": {"Code": "ConditionalCheckFailedException"}}, "PutItem")
        if existing:
            self.items.remove(existing)
        self.items.append(Item)

    def query(self, **_kwargs):
        return {"Items": list(self.items)}

    def delete_item(self, Key, ReturnValues=None):  # noqa: N803
        self.deleted.append(Key)
        existing = self._find(Key["pk"], Key["sk"])
        if existing:
            self.items.remove(existing)
        return {"Attributes": existing} if ReturnValues and existing else {}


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


def test_bee_utterance_without_wake_phrase_is_stored_only(fakes, monkeypatch):
    table, _ = fakes
    monkeypatch.setattr(handler, "ask_agent", lambda *a, **k: pytest.fail("agent should not be called"))
    body = {"utterance": {"text": "pass me the charger", "speaker": "A"}, "conversation_uuid": "c1"}
    resp = handler.post_event(body)
    assert resp["statusCode"] == 202
    assert table.items[0]["deviceId"] == "bee-1"
    assert table.items[0]["kind"] == "bee.utterance"
    assert table.items[0]["data"]["text"] == "pass me the charger"


def test_bee_wake_phrase_wakes_the_agent(fakes, monkeypatch):
    table, _ = fakes
    calls = []
    monkeypatch.setattr(handler, "ask_agent", lambda prompt, **k: calls.append(prompt) or "boo")
    body = {
        "type": "new-utterance",
        "data": {"utterance": {"text": "Spirits, is anyone here?"}, "conversation_uuid": "c2"},
    }
    resp = handler.post_event(body)
    assert json.loads(resp["body"])["reply"] == "boo"
    assert "Spirits, is anyone here?" in calls[0]
    assert [i["kind"] for i in table.items] == ["bee.utterance", "agent.reply"]


def test_non_bee_event_is_unchanged():
    assert handler.from_bee({"deviceId": "firetv-1", "kind": "remote.press", "data": {"key": "select"}}) is None


# ---- Ghost Channels scenes (docs/demo-scenes.md) ------------------------------------------------


def bee(text):
    return {"type": "new-utterance", "data": {"utterance": {"text": text}, "conversation_uuid": "c9"}}


def ghost_line(ts, asks, sk=None):
    return {
        "pk": "timeline",
        "sk": sk or f"{ts:013d}#g",
        "kind": "command.ghost",
        "ts": ts,
        "data": {"ghostId": "g1", "asks": asks},
    }


def record_agent(monkeypatch):
    calls = []

    def fake(prompt, actor_id, session_id=None):
        calls.append({"prompt": prompt, "session": session_id})
        return "boo"

    monkeypatch.setattr(handler, "ask_agent", fake)
    return calls


def test_ghosts_wake_word_matches_the_presenter_lines(fakes, monkeypatch):
    calls = record_agent(monkeypatch)
    for line in [
        "I call upon the ghosts here present.",
        "Introduce yourself, ghosts.",
        "Ghosts, what is the winner of this team going to spend their money on?",
    ]:
        handler.post_event(bee(line))
    assert len(calls) == 3


def test_bee_lines_share_one_demo_session(fakes, monkeypatch):
    calls = record_agent(monkeypatch)
    handler.post_event(bee("Ghosts, anyone here?"))
    handler.post_event(bee("Spirits, are you there?"))
    assert calls[0]["session"] == calls[1]["session"] == handler.DEMO_SESSION_ID
    assert len(handler.DEMO_SESSION_ID) >= 33  # AgentCore's minimum session id length


def test_fallback_shaped_bee_lines_join_the_demo_session(fakes, monkeypatch):
    table, _ = fakes
    calls = record_agent(monkeypatch)
    fallback = json.loads((Path(__file__).resolve().parents[3] / "contracts" / "ask-fallback.json").read_text())
    handler.post_event(fallback)
    handler.post_event(bee("Ghosts, are you there?"))
    assert calls[0]["session"] == calls[1]["session"] == handler.DEMO_SESSION_ID
    assert table.items[0]["data"]["woke"] is True


def test_other_devices_keep_their_own_sessions(fakes, monkeypatch):
    calls = record_agent(monkeypatch)
    handler.post_event({"deviceId": "cam-1", "kind": "motion", "askAgent": True})
    assert calls[0]["session"] is None


def test_reply_window_wakes_the_answer_without_a_wake_word(fakes, monkeypatch):
    table, _ = fakes
    calls = record_agent(monkeypatch)
    table.items.append(ghost_line(handler._now_ms() - 5_000, asks=True))
    handler.post_event(bee("A very large team dinner."))
    assert len(calls) == 1
    assert "answered the ghost" in calls[0]["prompt"]
    assert table.items[1]["data"]["woke"] is True


def test_reply_window_is_used_once(fakes, monkeypatch):
    table, _ = fakes
    calls = record_agent(monkeypatch)
    table.items.append(ghost_line(handler._now_ms() - 5_000, asks=True))
    handler.post_event(bee("A very large team dinner."))
    handler.post_event(bee("pass me the charger"))  # chatter after the answer: stored only
    assert len(calls) == 1


def test_reply_window_closed_when_ghost_did_not_ask_or_too_old(fakes, monkeypatch):
    table, _ = fakes
    calls = record_agent(monkeypatch)
    now = handler._now_ms()
    table.items.append(ghost_line(now - 5_000, asks=False))
    handler.post_event(bee("nice one"))
    table.items.clear()
    table.items.append(ghost_line(now - (handler.REPLY_WINDOW_SECONDS + 5) * 1000, asks=True))
    handler.post_event(bee("sorry, what?"))
    assert calls == []


def test_async_agent_returns_at_once_and_runs_in_the_background(fakes, monkeypatch):
    table, _ = fakes
    invoked = []

    class FakeLambda:
        def invoke(self, **kwargs):
            invoked.append(kwargs)

    monkeypatch.setattr(handler, "SELF_FUNCTION_NAME", "device-api")
    monkeypatch.setattr(handler, "_lambda_client", FakeLambda())
    monkeypatch.setattr(handler, "ask_agent", lambda *a, **k: pytest.fail("agent must not run inside the request"))
    resp = handler.handler(http("POST /events", bee("Introduce yourself, ghosts.")), None)
    body = json.loads(resp["body"])
    assert resp["statusCode"] == 202 and body["queued"] is True and body["reply"] is None
    assert invoked[0]["InvocationType"] == "Event"
    job = json.loads(invoked[0]["Payload"])["asyncAsk"]
    assert job["sessionId"] == handler.DEMO_SESSION_ID

    calls = record_agent(monkeypatch)
    assert handler.handler({"asyncAsk": job}, None) == {"ok": True}
    assert calls[0]["prompt"] == job["prompt"]
    assert table.items[-1]["kind"] == "agent.reply"


def test_async_agent_failure_lands_on_the_timeline(fakes, monkeypatch):
    table, _ = fakes

    def boom(*a, **k):
        raise RuntimeError("model said no")

    monkeypatch.setattr(handler, "ask_agent", boom)
    handler.try_start_turn("s")
    assert handler.handler({"asyncAsk": {"prompt": "p", "actorId": "bee-1", "sessionId": "s"}}, None) == {"ok": True}
    errors = [i for i in table.items if i.get("kind") == "agent.error"]
    assert errors[-1]["data"]["message"] == "model said no"
    assert table._find("agentlock", "s") is None  # a failed turn still frees the session


def test_agent_client_waits_long_enough_and_never_retries(monkeypatch):
    seen = {}
    monkeypatch.setattr(handler, "_agentcore", None)
    monkeypatch.setattr(handler.boto3, "client", lambda name, config=None: seen.update(name=name, config=config) or "c")
    assert handler._agent_client() == "c"
    assert seen["name"] == "bedrock-agentcore"
    assert seen["config"].read_timeout == handler.AGENT_READ_TIMEOUT_SECONDS == 110
    assert seen["config"].retries == {"total_max_attempts": 1}


# ---- one turn at a time per session ------------------------------------------------------------


class FakeLambda:
    def __init__(self):
        self.invoked = []

    def invoke(self, **kwargs):
        self.invoked.append(json.loads(kwargs["Payload"])["asyncAsk"])


@pytest.fixture
def async_mode(monkeypatch):
    fake = FakeLambda()
    monkeypatch.setattr(handler, "SELF_FUNCTION_NAME", "device-api")
    monkeypatch.setattr(handler, "_lambda_client", fake)
    return fake


def test_a_line_during_a_running_turn_waits_instead_of_starting_a_second_call(fakes, async_mode):
    first = json.loads(handler.post_event(bee("Ghosts, introduce yourselves."))["body"])
    second = json.loads(handler.post_event(bee("Ghosts, are you there?"))["body"])
    assert first["queued"] and not first["waiting"]
    assert second["queued"] and second["waiting"]
    assert len(async_mode.invoked) == 1  # only one agent call on the session


def test_a_burst_keeps_only_the_newest_waiting_line(fakes, async_mode):
    handler.post_event(bee("Ghosts, one"))
    handler.post_event(bee("Ghosts, two"))
    handler.post_event(bee("Ghosts, three"))
    pending = handler.take_pending(handler.DEMO_SESSION_ID)
    assert "Ghosts, three" in pending["prompt"]


def test_the_running_turn_runs_the_waiting_line_then_frees_the_session(fakes, async_mode, monkeypatch):
    table, _ = fakes
    calls = record_agent(monkeypatch)
    handler.post_event(bee("Ghosts, introduce yourselves."))
    handler.post_event(bee("Ghosts, are you there?"))
    handler.handler({"asyncAsk": async_mode.invoked[0]}, None)
    assert ["introduce yourselves" in calls[0]["prompt"], "are you there" in calls[1]["prompt"]] == [True, True]
    assert len(calls) == 2
    assert table._find("agentlock", handler.DEMO_SESSION_ID) is None
    assert table._find("agentpending", handler.DEMO_SESSION_ID) is None
    third = json.loads(handler.post_event(bee("Ghosts, again"))["body"])
    assert not third["waiting"] and len(async_mode.invoked) == 2  # free again: a new call starts


def test_an_expired_lock_never_wedges_the_session(fakes):
    now = int(handler.time.time())
    assert handler.try_start_turn("s", now_s=now)
    assert not handler.try_start_turn("s", now_s=now + 1)
    assert handler.try_start_turn("s", now_s=now + handler.TURN_LOCK_SECONDS + 1)


def test_other_devices_are_not_locked(fakes, async_mode):
    for _ in range(2):
        handler.post_event({"deviceId": "cam-1", "kind": "motion", "askAgent": True})
    assert len(async_mode.invoked) == 2


def test_each_turn_in_a_chain_gets_a_fresh_lock(fakes, async_mode, monkeypatch):
    table, _ = fakes
    record_agent(monkeypatch)
    handler.post_event(bee("Ghosts, one"))
    handler.post_event(bee("Ghosts, two"))
    refreshed = []
    real = handler.refresh_turn
    monkeypatch.setattr(handler, "refresh_turn", lambda s: refreshed.append(s) or real(s))
    handler.handler({"asyncAsk": async_mode.invoked[0]}, None)
    assert refreshed == [handler.DEMO_SESSION_ID]
