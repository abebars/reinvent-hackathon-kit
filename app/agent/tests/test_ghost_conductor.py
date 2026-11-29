"""The demo conductor must pass a correct agent and catch a broken one (it runs against a fake local API)."""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "ghost_conductor.py"


def _load_conductor():
    spec = importlib.util.spec_from_file_location("ghost_conductor", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_conductor_passes_a_correct_agent():
    assert _load_conductor().run_selftest() == 0


def test_conductor_catches_a_broken_agent():
    assert _load_conductor().run_selftest(broken=True) > 0


def test_scripted_puppet_commands_use_valid_emotions():
    conductor = _load_conductor()
    emotions = conductor.load_emotions()
    scenes = conductor.scripted_commands("firetv-2", conductor.PLACEHOLDER_GHOSTS, emotions)
    names = [name for name, _ in scenes]
    assert names == [scene["name"] for scene in conductor.SCENES]
    for _, commands in scenes:
        for command in commands:
            assert command["params"]["emotion"] in emotions
            assert len(command["params"].get("text", "").split()) <= conductor.MAX_WORDS
