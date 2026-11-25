import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from devices.adapters.base import Command, DeviceAdapter  # noqa: E402
from devices.alexa import lambda_function as alexa  # noqa: E402


class RecordingAdapter(DeviceAdapter):
    def __init__(self, device_id):
        super().__init__(device_id, api_url="https://example.invalid")
        self.sent = []
        self.posted = []

    def send(self, command: Command) -> None:
        self.sent.append(command)

    def _post(self, path, body):
        self.posted.append((path, body))
        return {"ok": True}


def test_handle_raw_routes_own_commands_only():
    adapter = RecordingAdapter("tv-1")
    assert adapter.handle_raw({"deviceId": "tv-1", "action": "show", "params": {"text": "hi"}})
    assert adapter.handle_raw({"deviceId": "other", "action": "show"}) is None
    assert [c.action for c in adapter.sent] == ["show"]


def test_report_notifies_handlers_and_posts():
    adapter = RecordingAdapter("cam-1")
    seen = []
    adapter.on_event(lambda kind, data: seen.append(kind))
    adapter.report("motion", {"zone": "door"}, ask_agent=True)
    assert seen == ["motion"]
    path, body = adapter.posted[0]
    assert path == "/events" and body["askAgent"] is True and body["deviceId"] == "cam-1"


def _intent(name, query=None):
    slots = {"query": {"name": "query", "value": query}} if query else {}
    return {
        "session": {"sessionId": "s1", "user": {"userId": "amzn1.ask.account.TEST"}},
        "request": {"type": "IntentRequest", "intent": {"name": name, "slots": slots}},
    }


def test_alexa_launch():
    out = alexa.lambda_handler({"request": {"type": "LaunchRequest"}}, None)
    assert "Kit" in out["response"]["outputSpeech"]["text"]


def test_alexa_forwards_query(monkeypatch):
    monkeypatch.setattr(alexa, "ask_agent", lambda q, u, s: f"you said {q}")
    out = alexa.lambda_handler(_intent("AskAgentIntent", "turn the lights red"), None)
    assert out["response"]["outputSpeech"]["text"] == "you said turn the lights red"
    assert out["response"]["shouldEndSession"] is False


def test_alexa_never_goes_silent(monkeypatch):
    def boom(*_):
        raise TimeoutError

    monkeypatch.setattr(alexa, "ask_agent", boom)
    out = alexa.lambda_handler(_intent("AskAgentIntent", "hi"), None)
    assert "thinking" in out["response"]["outputSpeech"]["text"]


def test_alexa_stop():
    out = alexa.lambda_handler(_intent("AMAZON.StopIntent"), None)
    assert out["response"]["shouldEndSession"] is True


def test_interaction_model_is_valid_json():
    model = json.loads((Path(alexa.__file__).parent / "interaction_model.json").read_text())
    assert model["interactionModel"]["languageModel"]["invocationName"] == "hack kit"
