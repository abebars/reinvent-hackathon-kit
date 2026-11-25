import pytest
from parse import parse_payload
from prompts import system_prompt


def test_plain_prompt():
    assert parse_payload({"prompt": "hi", "actorId": "u1"}) == ("hi", "u1")


def test_defaults_actor():
    assert parse_payload({"prompt": "hi"}) == ("hi", "default")


def test_rejects_non_string_prompt():
    with pytest.raises(ValueError):
        parse_payload({"prompt": 5})


def test_strips_trailing_tool_use():
    messages = [
        {"role": "user", "content": [{"text": "hi"}]},
        {"role": "assistant", "content": [{"toolUse": {"name": "x"}}]},
    ]
    prompt, _ = parse_payload({"messages": messages})
    assert prompt == [messages[0]]


def test_system_prompt_keeps_safety_rules():
    assert "ask first" in system_prompt()
