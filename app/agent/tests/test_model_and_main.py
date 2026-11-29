import importlib

from model import load


class RecordingModel:
    def __init__(self, **config):
        self.config = config


def test_the_model_has_no_guardrail_unless_one_is_configured(monkeypatch):
    monkeypatch.setattr(load, "BedrockModel", RecordingModel)
    monkeypatch.delenv("GUARDRAIL_ID", raising=False)
    monkeypatch.delenv("MODEL_ID", raising=False)
    assert load.load_model().config == {
        "model_id": load.DEFAULT_MODEL_ID,
        "max_tokens": 600,
        "temperature": 0.7,
    }


def test_a_bedrock_guardrail_is_attached_when_configured(monkeypatch):
    monkeypatch.setattr(load, "BedrockModel", RecordingModel)
    monkeypatch.setenv("GUARDRAIL_ID", "gr-123")
    assert load.load_model().config["guardrail_id"] == "gr-123"
    assert load.load_model().config["guardrail_version"] == "DRAFT"
    monkeypatch.setenv("GUARDRAIL_VERSION", "2")
    assert load.load_model().config["guardrail_version"] == "2"


def test_the_agent_entrypoint_loads_and_uses_only_the_ghost_tools():
    main = importlib.import_module("main")
    assert {t.tool_name for t in main.tools} == {"list_ghosts", "summon_ghosts", "ghost_say"}
    assert main.app is not None
