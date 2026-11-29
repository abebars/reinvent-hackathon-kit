"""A long saved session must not slow the show: only the recent turns reach the model."""

from history import KEEP_MESSAGES, trim_history


def user(text):
    return {"role": "user", "content": [{"text": text}]}


def assistant_call(i):
    return {"role": "assistant", "content": [{"toolUse": {"toolUseId": f"t{i}", "name": "ghost_say", "input": {}}}]}


def tool_result(i):
    return {
        "role": "user",
        "content": [{"toolResult": {"toolUseId": f"t{i}", "status": "success", "content": [{"text": "{}"}]}}],
    }


def assistant_text(text="ok"):
    return {"role": "assistant", "content": [{"text": text}]}


def one_turn(i):
    return [user(f"line {i}"), assistant_call(i), tool_result(i), assistant_text()]


def test_a_short_history_is_left_alone():
    messages = one_turn(0) + one_turn(1)
    assert trim_history(messages) is messages


def test_a_long_history_is_cut_to_the_recent_turns():
    messages = [m for i in range(200) for m in one_turn(i)]
    kept = trim_history(messages)
    assert len(kept) <= KEEP_MESSAGES
    assert kept[-1] is messages[-1]


def test_the_kept_history_never_starts_in_the_middle_of_a_tool_call():
    for keep in range(5, 25):
        kept = trim_history([m for i in range(50) for m in one_turn(i)], keep=keep)
        assert kept[0]["role"] == "user"
        assert not any("toolResult" in block for block in kept[0]["content"])


def test_every_tool_call_kept_still_has_its_result():
    kept = trim_history([m for i in range(50) for m in one_turn(i)], keep=15)
    calls = [b["toolUse"]["toolUseId"] for m in kept for b in m["content"] if "toolUse" in b]
    results = [b["toolResult"]["toolUseId"] for m in kept for b in m["content"] if "toolResult" in b]
    assert calls == results


def test_an_empty_history_is_fine():
    assert trim_history([]) == []
