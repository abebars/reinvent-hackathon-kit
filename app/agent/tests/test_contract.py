"""The message contract: the samples are valid, the builders make valid messages, bad messages are caught."""

import copy
import json
from pathlib import Path

import pytest
from contract import ACTIONS, MAX_WORDS, envelope, ghost_params, validate

CONTRACTS = Path(__file__).resolve().parents[3] / "contracts"
SAMPLES = sorted((CONTRACTS / "ws").glob("*.json"))
EMOTIONS = set(json.loads((CONTRACTS / "emotions.json").read_text())["emotions"])


def _load(path: Path) -> dict:
    return json.loads(path.read_text())


def test_there_is_a_sample_for_every_action():
    assert {_load(p)["action"] for p in SAMPLES} == set(ACTIONS)


@pytest.mark.parametrize("path", SAMPLES, ids=lambda p: p.name)
def test_every_sample_is_valid(path):
    assert validate(_load(path), EMOTIONS) == []


@pytest.mark.parametrize("path", SAMPLES, ids=lambda p: p.name)
def test_samples_agree_with_the_json_schema(path):
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((CONTRACTS / "ws-message.schema.json").read_text())
    jsonschema.validate(_load(path), schema)


def test_sample_ids_are_unique_and_sequences_go_up():
    messages = [_load(p) for p in SAMPLES]
    assert len({m["id"] for m in messages}) == len(messages)
    assert len({m["seq"] for m in messages}) == len(messages)


def test_builders_make_valid_messages():
    params = ghost_params(
        "talk",
        "example-ghost",
        "smug",
        name="Example Ghost",
        image_url="/ghosts/example-ghost.png",
        text="A short line.",
        audio_url="https://example.invalid/a.mp3",
        asks=True,
        listen_ms=45000,
    )
    message = envelope("firetv-1", "ghost", params)
    assert validate(message, EMOTIONS) == []
    assert message["v"] == 1


def test_sequence_numbers_go_up():
    first = envelope("firetv-1", "clear", {})
    second = envelope("firetv-1", "clear", {})
    assert second["seq"] > first["seq"]
    assert first["id"] != second["id"]


def _sample(name: str) -> dict:
    return copy.deepcopy(_load(CONTRACTS / "ws" / f"{name}.json"))


def _with(message: dict, **changes) -> dict:
    for key, value in changes.items():
        if key.startswith("params."):
            message["params"][key.removeprefix("params.")] = value
        else:
            message[key] = value
    return message


# (a message, a fragment of the expected problem, True if the JSON schema also rejects it)
BAD = [
    (_with(_sample("clear"), v=2), "v must be", True),
    (_with(_sample("clear"), action="dance"), "action must be", True),
    (_with(_sample("clear"), id="x"), "id must be", True),
    (_with(_sample("clear"), params={"x": 1}), "empty for clear", True),
    (_with(_sample("ghost-talk"), **{"params.state": "shout"}), "params.state", True),
    (_with(_sample("ghost-talk"), **{"params.ghostId": "Bad Id"}), "ghostId", True),
    (_with(_sample("ghost-talk"), **{"params.imageUrl": "ghosts/x.png"}), "imageUrl", True),
    (_with(_sample("ghost-talk"), **{"params.audioUrl": "file:///a.mp3"}), "audioUrl", True),
    (_with(_sample("ghost-talk"), **{"params.listenMs": 10}), "listenMs", True),
    (_with(_sample("nudge-cursor"), **{"params.durationMs": 100}), "durationMs", True),
    (_with(_sample("flicker"), **{"params.durationMs": 99999}), "durationMs", True),
    (_with(_sample("policy-deny"), **{"params.decision": "MAYBE"}), "decision", True),
    (_with(_sample("theme"), params={}), "background or accent", True),
    (_with(_sample("ghost-talk"), **{"params.text": " ".join(["word"] * (MAX_WORDS + 1))}), "words or fewer", False),
    (_with(_sample("ghost-talk"), **{"params.emotion": "furious"}), "emotion list", False),
    (_with(_sample("ghost-talk"), **{"params.voice": "Amy"}), "voice must be an object", True),
    (_with(_sample("ghost-talk"), **{"params.voice": {"rate": 5}}), "voice.rate", True),
    (_with(_sample("ghost-talk"), **{"params.voice": {"pitch": True}}), "voice.pitch", True),
    (_with(_sample("ghost-talk"), **{"params.voice": {"locale": "english"}}), "voice.locale", True),
]


@pytest.mark.parametrize(("message", "fragment", "structural"), BAD, ids=lambda v: str(v)[:30])
def test_bad_messages_are_caught(message, fragment, structural):
    problems = validate(message, EMOTIONS)
    assert any(fragment in problem for problem in problems), problems
    if structural:
        jsonschema = pytest.importorskip("jsonschema")
        schema = json.loads((CONTRACTS / "ws-message.schema.json").read_text())
        assert not jsonschema.Draft202012Validator(schema).is_valid(message)


def test_talk_and_appear_need_their_fields():
    talk = _sample("ghost-talk")
    del talk["params"]["text"]
    assert any("text is required" in p for p in validate(talk, EMOTIONS))
    appear = _sample("ghost-appear")
    del appear["params"]["imageUrl"]
    assert any("imageUrl is required" in p for p in validate(appear, EMOTIONS))


def test_non_objects_are_rejected():
    assert validate("hello") == ["message must be a JSON object"]


# A presigned S3 URL from a role carries a long session token (the deployed agent's were over 1,000 characters).
LONG_AUDIO_URL = "https://bucket.s3.amazonaws.com/audio/x.mp3?X-Amz-Security-Token=" + "A" * 2400


def test_a_long_presigned_audio_url_is_valid():
    message = _with(_sample("ghost-talk"), **{"params.audioUrl": LONG_AUDIO_URL})
    assert validate(message, EMOTIONS) == []


def test_an_audio_url_over_the_limit_is_caught():
    message = _with(_sample("ghost-talk"), **{"params.audioUrl": "https://a.example/" + "A" * 5000})
    assert any("audioUrl" in error for error in validate(message, EMOTIONS))
