"""The ghost files must stay consistent with each other and with the shared emotion list."""

import json
from pathlib import Path

GHOSTS_DIR = Path(__file__).resolve().parents[1] / "ghosts"
EMOTIONS_FILE = Path(__file__).resolve().parents[3] / "contracts" / "emotions.json"


def _registry() -> list[dict]:
    return json.loads((GHOSTS_DIR / "ghosts.json").read_text())["ghosts"]


def test_every_ghost_has_a_character_file():
    for ghost in _registry():
        assert (GHOSTS_DIR / f"{ghost['id']}.md").is_file()


def test_ghost_ids_are_unique():
    ids = [ghost["id"] for ghost in _registry()]
    assert len(ids) == len(set(ids))


def test_ghost_emotions_come_from_the_shared_vocabulary():
    vocabulary = set(json.loads(EMOTIONS_FILE.read_text())["emotions"])
    for ghost in _registry():
        allowed = set(ghost["allowedEmotions"])
        assert allowed <= vocabulary, ghost["id"]
        assert ghost["defaultEmotion"] in allowed, ghost["id"]
