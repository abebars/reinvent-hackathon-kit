"""scripts/bee_latency.py must exercise the real Bee handler path and time it (fake API on localhost)."""

import importlib.util
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "device_api"))
import handler  # noqa: E402
from test_handler import FakeBus, FakeTable  # noqa: E402


def _load():
    spec = importlib.util.spec_from_file_location("bee_latency", ROOT / "scripts" / "bee_latency.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bee_latency = _load()


def test_payload_is_a_bee_utterance_for_the_handler():
    out = handler.from_bee(bee_latency.bee_payload("Ghosts, are you there?"))
    assert out["deviceId"] == "bee-1" and out["kind"] == "bee.utterance"
    assert out["askAgent"] is True


def test_finds_the_marked_line_and_the_first_agent_action_after_it():
    events = [
        {"sk": "0000000000300#c", "kind": "command.ghost", "deviceId": "firetv-1", "ts": 300},
        {"sk": "0000000000200#b", "kind": "bee.utterance", "data": {"text": "Ghosts? abc123"}, "ts": 200},
        {"sk": "0000000000100#a", "kind": "agent.reply", "ts": 100},  # older than the line: not ours
    ]
    line = bee_latency.find_utterance(events, "abc123")
    assert line["ts"] == 200
    assert bee_latency.find_agent_action(events, line)["kind"] == "command.ghost"
    assert bee_latency.find_utterance(events, "zzz") is None


@pytest.fixture
def fake_api(monkeypatch):
    monkeypatch.setattr(handler, "_table", FakeTable())
    monkeypatch.setattr(handler, "_events", FakeBus())
    monkeypatch.setattr(handler, "SELF_FUNCTION_NAME", "")  # run the agent inline
    monkeypatch.setattr(handler, "ask_agent", lambda prompt, actor_id, session_id=None: "boo")

    class Api(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def _route(self, method):
            path, _, query = self.path.partition("?")
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode() or None
            params = dict(p.split("=", 1) for p in query.split("&") if "=" in p)
            event = {"routeKey": f"{method} {path}", "requestContext": {}, "body": body}
            resp = handler.handler({**event, "queryStringParameters": params}, None)
            self.send_response(resp["statusCode"])
            self.end_headers()
            self.wfile.write(resp["body"].encode())

        def do_GET(self):
            self._route("GET")

        def do_POST(self):
            self._route("POST")

    server = HTTPServer(("127.0.0.1", 0), Api)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_api_mode_times_door_and_agent(fake_api, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["bee_latency", "api", "--api", fake_api, "--timeout", "5"])
    assert bee_latency.main() == 0
    out = capsys.readouterr().out
    assert "bee.utterance" in out and "agent.reply" in out


def test_no_wake_mode_leaves_the_ghosts_asleep(fake_api, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["bee_latency", "api", "--api", fake_api, "--no-wake", "--timeout", "5"])
    assert bee_latency.main() == 0
    assert "agent" not in capsys.readouterr().out.split("bee.utterance")[-1]
    assert not [i for i in handler._table.items if i["kind"].startswith("agent.")]


def test_rejects_a_plain_http_url():
    with pytest.raises(SystemExit):
        bee_latency.post_json("http://example.com/events", {})


def _load_forwarder():
    spec = importlib.util.spec_from_file_location("bee_forward", ROOT / "scripts" / "bee_forward.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_forwarder_posts_bee_json_lines_into_the_real_handler(fake_api):
    import io

    forwarder = _load_forwarder()
    lines = [
        "Streaming events...",  # CLI banner: ignored
        json.dumps({"type": "new-utterance", "data": {"utterance": {"text": "Ghosts, anyone?"}}}),
        json.dumps({"utterance": {"text": "just chatter"}, "conversation_uuid": "c1"}),
        json.dumps({"type": "update-conversation", "data": {}}),  # not an utterance: skipped
    ]
    out = io.StringIO()
    assert forwarder.forward(lines, f"{fake_api}/events", quiet=False, out=out) == 2
    kinds = [i["kind"] for i in handler._table.items]
    assert kinds.count("bee.utterance") == 2 and "agent.reply" in kinds


def test_noisy_room_filters_keep_only_the_presenter_and_cue_lines():
    forwarder = _load_forwarder()
    kw = forwarder.keywords_from_env("demo")
    assert forwarder.keep("I call upon the ghosts here present", "Me", ["me"], kw) is None
    assert forwarder.keep("want coffee?", "Me", ["me"], kw) == "no cue word"
    assert forwarder.keep("Ghosts, hello", "speaker 2", ["me"], kw).startswith("speaker")
    assert forwarder.keep("anything at all", "", [], []) is None
