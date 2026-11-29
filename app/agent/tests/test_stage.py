import json
from pathlib import Path

import contract
from ghost_fakes import FakeSpeaker, make_stage

EMOTIONS = set(
    json.loads((Path(__file__).resolve().parents[3] / "contracts" / "emotions.json").read_text())["emotions"]
)


def _published(stage):
    return stage.publisher.messages


def test_summon_makes_every_ghost_appear_with_valid_messages():
    stage = make_stage()
    result = stage.summon()
    assert result["status"] == "sent"
    messages = _published(stage)
    assert len(messages) == len(stage.cast) == 3
    for message in messages:
        assert contract.validate(message, EMOTIONS) == []
        assert message["params"]["state"] == "appear"
        assert message["deviceId"] == "firetv-1"
    assert [m["seq"] for m in messages] == sorted(m["seq"] for m in messages)
    assert len({m["id"] for m in messages}) == 3


def test_summon_can_pick_ghosts_and_rejects_unknown_ones():
    stage = make_stage()
    assert stage.summon(["ghost-b"])["ghosts"] == ["ghost-b"]
    assert stage.summon(["nobody"])["status"] == "error"
    assert len(_published(stage)) == 1


def test_say_sends_a_valid_talk_message_with_voice_and_hint():
    stage = make_stage()
    result = stage.say("ghost-a", "smug", "Savings Plans for ghosts. Commit to a year of haunting.")
    assert result == {"status": "sent", "ghostId": "ghost-a", "emotion": "smug", "asks": False, "voice": True}
    (message,) = _published(stage)
    assert contract.validate(message, EMOTIONS) == []
    params = message["params"]
    assert params["state"] == "talk"
    assert params["audioUrl"] == "https://example.invalid/voice.mp3"
    assert params["voice"] == {"voiceId": "Amy"}
    assert params["name"] == "Ghost A"
    assert "asks" not in params


def test_asking_a_question_opens_the_reply_window():
    stage = make_stage()
    stage.actor_id = "bee-1"
    stage.say("ghost-b", "weary", "Who is paying for the snacks?", asks=True)
    (message,) = _published(stage)
    assert message["params"]["asks"] is True
    assert message["params"]["listenMs"] == 45000
    assert stage.state.reply_window("bee-1")["ghostId"] == "ghost-b"


def test_a_statement_does_not_open_a_window():
    stage = make_stage()
    stage.say("ghost-a", "smug", "Not a question.", asks=True)  # no question mark, so asks is dropped
    assert stage.state.reply_window("bee-1") is None
    assert "asks" not in _published(stage)[0]["params"]


def test_unknown_ghost_sends_nothing():
    stage = make_stage()
    result = stage.say("nobody", "smug", "Hello.")
    assert result["status"] == "error"
    assert "ghost-a" in result["error"]
    assert _published(stage) == []


def test_a_bad_emotion_and_an_unsafe_line_are_fixed_before_sending():
    stage = make_stage()
    bad_emotion = stage.say("ghost-a", "furious", "A tidy line.")
    assert bad_emotion["emotion"] == "smug"
    unsafe = stage.say("ghost-a", "smug", "Well, shit.")
    assert "replaced" in unsafe["note"]
    for message in _published(stage):
        assert contract.validate(message, EMOTIONS) == []
        assert "shit" not in message["params"]["text"]


def test_a_failing_voice_still_sends_the_text():
    stage = make_stage(speaker=FakeSpeaker(fail=True))
    result = stage.say("ghost-a", "smug", "The show goes on.")
    assert result["status"] == "sent"
    assert result["voice"] is False
    assert "audioUrl" not in _published(stage)[0]["params"]


def test_relative_image_paths_become_absolute_with_an_asset_base():
    stage = make_stage(asset_base="https://cdn.example.com/")
    stage.summon(["ghost-a"])
    assert _published(stage)[0]["params"]["imageUrl"] == "https://cdn.example.com/ghosts/ghost-a.png"


def test_the_roster_lists_each_ghost_and_its_emotions():
    roster = make_stage().roster()
    assert [r["ghostId"] for r in roster] == ["ghost-a", "ghost-b", "ghost-c"]
    assert all(r["allowedEmotions"] for r in roster)
