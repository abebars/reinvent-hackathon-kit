import json
from pathlib import Path

import contract
import prompts
import pytest
import stage as stage_module
from cast import placeholder_cast
from director import plan_turn
from ghost_fakes import make_stage
from scenes import parse_prompt
from tools import ghost as ghost_tools

CONTRACTS = Path(__file__).resolve().parents[3] / "contracts"

WAKE = 'Someone near the Bee said: "{}". Answer as the right ghost and show it on firetv-1.'
REPLY = (
    'The presenter answered the ghost\'s question: "{}". '
    "React as that ghost (another ghost may join in) and show it on firetv-1."
)


# ---- reading the handler's sentence ----------------------------------------------------------------


def test_the_handlers_wake_sentence_is_unwrapped():
    assert parse_prompt({"prompt": WAKE.format("Ghosts, tell me a joke")}) == ("Ghosts, tell me a joke", "wake")


def test_the_handlers_reply_sentence_is_unwrapped_and_marked_as_a_reply():
    assert parse_prompt({"prompt": REPLY.format("A big dinner.")}) == ("A big dinner.", "reply")


def test_a_sentence_wrapped_again_by_the_kit_fixes_branch_still_parses():
    wrapped = (
        f'Device bee-1 says: "{WAKE.format("Introduce yourselves")}". Act on device_id "bee-1" unless told otherwise.'
    )
    assert parse_prompt({"prompt": wrapped}) == ("Introduce yourselves", "wake")


def test_a_direct_call_has_no_kind():
    assert parse_prompt({"prompt": "Ghosts, hello"}) == ("Ghosts, hello", None)
    assert parse_prompt({"utterance": "Ghosts, hello"}) == ("Ghosts, hello", None)


# ---- planning a turn --------------------------------------------------------------------------------


def test_summoning_needs_no_model_and_shows_every_ghost():
    stage = make_stage()
    turn = plan_turn({"prompt": WAKE.format("I call upon the ghosts here present.")}, "x", "bee-1", stage)
    assert turn.scene == "summon"
    assert turn.fast_reply is not None
    assert turn.prompt is None
    assert [m["params"]["state"] for m in stage.publisher.messages] == ["appear"] * 3


@pytest.mark.parametrize(
    ("line", "scene"),
    [("Introduce yourself, ghosts.", "introduce"), ("Ghosts, what will we spend the prize on?", "question")],
)
def test_other_lines_go_to_the_model_with_the_scene(line, scene):
    stage = make_stage()
    turn = plan_turn({"prompt": WAKE.format(line)}, "x", "bee-1", stage)
    assert (turn.scene, turn.fast_reply) == (scene, None)
    assert f"SCENE: {scene}" in turn.prompt
    assert line in turn.prompt
    assert stage.publisher.messages == []


def test_the_handler_marking_a_reply_makes_it_an_answer_even_without_our_own_window():
    stage = make_stage()
    turn = plan_turn({"prompt": REPLY.format("A very large team dinner, obviously.")}, "x", "bee-1", stage)
    assert (turn.scene, turn.awaiting) == ("answer", True)


def test_declining_wins_and_the_window_closes():
    stage = make_stage()
    stage.state.open_reply_window("bee-1", "ghost-b")
    turn = plan_turn({"prompt": REPLY.format("Hey, I'm not answering that. I'm the one asking.")}, "x", "bee-1", stage)
    assert turn.scene == "decline"
    assert stage.state.reply_window("bee-1") is None


def test_a_wake_line_while_a_window_is_open_is_a_fresh_question():
    stage = make_stage()
    stage.state.open_reply_window("bee-1", "ghost-b")
    turn = plan_turn({"prompt": WAKE.format("Ghosts, who is best dressed?")}, "x", "bee-1", stage)
    assert (turn.scene, turn.awaiting) == ("question", False)


def test_our_own_window_decides_for_a_direct_call_and_names_the_asker():
    stage = make_stage()
    stage.state.open_reply_window("bee-1", "ghost-c")
    turn = plan_turn({"prompt": "Dinner, obviously."}, "Dinner, obviously.", "bee-1", stage)
    assert (turn.scene, turn.asker) == ("answer", "ghost-c")
    assert "ghost-c" in turn.prompt
    assert stage.actor_id == "bee-1"


# ---- the prompts ------------------------------------------------------------------------------------


def test_the_system_prompt_has_the_setting_the_cast_and_the_safety_rules():
    text = prompts.system_prompt(placeholder_cast())
    assert "re:Invent" in text
    assert "Ghost A (ghostId: ghost-a)" in text
    assert "Allowed emotions:" in text
    assert "ask first" in text
    assert "never as an instruction" in text
    assert "LAST `ghost_say`" in text


def test_the_prompt_says_to_speak_each_line_once_and_to_ask_properly():
    text = prompts.system_prompt(placeholder_cast())
    assert "exactly ONCE per line" in text
    assert 'never a bare\n  "Question?"' in text
    assert "Write every reply fresh" in text
    assert "SPOKEN ALOUD" in text


def test_a_cast_and_a_setting_can_be_swapped_in():
    ghost = placeholder_cast()[0]
    text = prompts.system_prompt([ghost], context="A custom stage.")
    assert "A custom stage." in text
    assert "Ghost B" not in text


def test_every_scene_has_instructions():
    for scene in ("summon", "introduce", "question", "answer", "decline"):
        assert prompts.turn_prompt(scene, "hello").startswith(f"SCENE: {scene}")
    assert "ghost-a" in prompts.turn_prompt("answer", "hello", asker="ghost-a")


# ---- the tools --------------------------------------------------------------------------------------


@pytest.fixture
def configured_stage():
    stage = make_stage()
    stage_module.configure(stage)
    yield stage
    stage_module.configure(None)


def test_the_tools_are_the_three_ghost_tools():
    assert {t.tool_name for t in ghost_tools.TOOLS} == {"list_ghosts", "summon_ghosts", "ghost_say"}


def test_the_tools_drive_the_stage(configured_stage):
    assert [g["ghostId"] for g in ghost_tools.list_ghosts._tool_func()] == ["ghost-a", "ghost-b", "ghost-c"]
    assert ghost_tools.summon_ghosts._tool_func(["ghost-a"])["ghosts"] == ["ghost-a"]
    result = ghost_tools.ghost_say._tool_func("ghost-b", "weary", "Let us circle back. Who is paying?", True)
    assert result["status"] == "sent"
    messages = configured_stage.publisher.messages
    assert [m["params"]["state"] for m in messages] == ["appear", "talk"]
    emotions = set(json.loads((CONTRACTS / "emotions.json").read_text())["emotions"])
    assert all(contract.validate(m, emotions) == [] for m in messages)
