import json
from pathlib import Path

from cast import load_cast, load_cast_or_placeholders, load_context, placeholder_cast

EMOTIONS = set(
    json.loads((Path(__file__).resolve().parents[3] / "contracts" / "emotions.json").read_text())["emotions"]
)


def test_placeholders_are_used_while_no_ghosts_are_defined():
    cast, placeholders = load_cast_or_placeholders()
    if not load_cast():  # true until the team adds real ghosts
        assert placeholders is True
        assert len(cast) == 3


def test_placeholder_ghosts_use_only_known_emotions():
    for ghost in placeholder_cast():
        assert set(ghost.allowed_emotions) <= EMOTIONS
        assert ghost.default_emotion in ghost.allowed_emotions
        assert ghost.bible


def test_a_ghost_is_loaded_with_its_character_file(tmp_path):
    (tmp_path / "ghosts.json").write_text(
        json.dumps(
            {
                "ghosts": [
                    {
                        "id": "tester",
                        "name": "Test Ghost",
                        "title": "A tester",
                        "voice": {"voiceId": "Amy", "engine": "neural"},
                        "defaultEmotion": "smug",
                        "allowedEmotions": ["smug", "neutral"],
                    }
                ]
            }
        )
    )
    (tmp_path / "tester.md").write_text("# Test Ghost\nLikes testing.")
    cast = load_cast(tmp_path)
    assert [g.id for g in cast] == ["tester"]
    assert "Likes testing" in cast[0].bible
    assert cast[0].image_url == "/ghosts/tester.png"
    assert cast[0].voice_hint() == {"voiceId": "Amy"}
    assert cast[0].summary()["allowedEmotions"] == ["smug", "neutral"]


def test_a_missing_or_broken_registry_means_no_ghosts(tmp_path):
    assert load_cast(tmp_path) == []
    (tmp_path / "ghosts.json").write_text("not json")
    assert load_cast(tmp_path) == []


def test_the_stage_setting_is_loaded():
    assert "re:Invent" in load_context()
    assert load_context(Path("/nonexistent")) == ""
