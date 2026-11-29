"""One ghost answers a question, an introduction has every ghost, and a loop cannot run on."""

from cast import placeholder_cast
from director import plan_turn
from ghost_fakes import make_stage

WAKE = 'Someone near the Bee said: "{}". Answer as the right ghost and show it on firetv-1.'


def begin(stage, line):
    return plan_turn({"prompt": WAKE.format(line)}, line, "bee-1", stage)


def test_a_question_gets_one_line_and_the_rest_are_stopped():
    stage = make_stage()
    begin(stage, "Ghosts, what is the best snack?")
    assert stage.say("ghost-a", "smug", "Crisps, obviously. Who is bringing them?", asks=True)["status"] == "sent"
    stopped = stage.say("ghost-b", "weary", "I disagree with that completely.")
    assert stopped["status"] == "stop"
    assert "Stop now" in stopped["note"]
    assert len(stage.publisher.messages) == 1


def test_an_introduction_has_a_line_for_every_ghost_and_no_more():
    stage = make_stage()
    begin(stage, "Introduce yourself, ghosts.")
    for ghost in placeholder_cast():
        assert stage.say(ghost.id, ghost.default_emotion, f"I am {ghost.name}, and I am here.")["status"] == "sent"
    assert stage.say("ghost-a", "smug", "One more thing I forgot to say.")["status"] == "stop"
    assert len(stage.publisher.messages) == 3


def test_an_answer_may_have_a_chime_in_but_not_a_ramble():
    stage = make_stage()
    begin(stage, "Ghosts, hello")
    stage.scene = "answer"
    stage._lines = 0
    for n in range(3):
        assert stage.say("ghost-a", "smug", f"Reaction number {n} is different.")["status"] == "sent"
    assert stage.say("ghost-b", "weary", "A fourth reaction nobody needs.")["status"] == "stop"


def test_a_new_turn_gets_a_fresh_budget():
    stage = make_stage()
    begin(stage, "Ghosts, first question?")
    stage.say("ghost-a", "smug", "First answer.")
    begin(stage, "Ghosts, second question?")
    assert stage.say("ghost-b", "weary", "Second answer.")["status"] == "sent"


def test_a_line_that_was_not_sent_does_not_use_up_the_budget():
    stage = make_stage()
    begin(stage, "Ghosts, what is the best snack?")
    assert stage.say("nobody", "smug", "Hello.")["status"] == "error"
    assert stage.say("ghost-a", "smug", "Crisps.")["status"] == "sent"


def test_the_example_lines_are_hidden_from_the_model_but_the_rest_of_the_file_is_not():
    from cast import load_cast

    for ghost in load_cast():
        shown = ghost.prompt_text()
        assert "## Example lines" not in shown and "## Interrupts" not in shown
        for section in ("## Life and death", "## Personality and voice", "## Emotions", "## Relationships"):
            assert section in shown, f"{ghost.id}: {section} missing from what the model sees"
        # nothing quoted from the example sections reaches the model
        for line in ghost.bible.split("## Example lines", 1)[1].splitlines():
            if line.startswith('- "'):
                assert line[3:-1] not in shown


def test_spoken_text_has_no_stage_directions_or_emoji():
    from guard import check_line

    ghost = placeholder_cast()[0]
    checked = check_line(
        ghost, "smug", "*sighs dramatically* Well, (pause) that is a #bold plan \U0001f47b & I love it."
    )
    assert checked.text == "Well, that is a bold plan and I love it."
    assert "removed stage directions or symbols" in checked.reasons


def test_the_question_prompt_asks_for_a_question_back_unless_turned_off():
    from prompts import turn_prompt

    assert "Every question the presenter asks gets a question back" in turn_prompt("question", "Ghosts, hi?")
    assert "may end by asking" in turn_prompt("question", "Ghosts, hi?", ask_back=False)
    assert "gets a question back" not in turn_prompt("introduce", "Introduce yourselves")


def test_ask_back_can_be_switched_off_with_an_environment_variable(monkeypatch):
    stage = make_stage()
    monkeypatch.setenv("ASK_BACK", "0")
    assert "may end by asking" in begin(stage, "Ghosts, what now?").prompt
    monkeypatch.delenv("ASK_BACK")
    assert "gets a question back" in begin(stage, "Ghosts, what now?").prompt


def test_the_ghosts_are_summoned_only_in_the_summon_scene():
    stage = make_stage()
    begin(stage, "I call upon the ghosts here present.")  # the summon scene sends the appear lines itself
    assert [m["params"]["state"] for m in stage.publisher.messages] == ["appear"] * 3
    begin(stage, "Ghosts, what is the best snack?")
    stopped = stage.summon(["ghost-a", "ghost-b"])
    assert stopped["status"] == "stop"
    assert len(stage.publisher.messages) == 3  # nothing was added after the question


def test_a_too_long_line_keeps_its_question_and_drops_the_extra_answer():
    from cast import placeholder_cast
    from guard import check_line

    ghost = placeholder_cast()[0]
    long_answer = (
        "It has been a solid demo with no major rollback errors and a surprisingly stable deploy overnight. "
        "The loading ring on my halo has barely twitched and the confetti landed exactly where it was meant to."
    )
    checked = check_line(ghost, "smug", f"{long_answer} Who is paying for the snacks?", asks=True)
    assert checked.asks is True
    assert checked.text.endswith("Who is paying for the snacks?")
    assert len(checked.text.split()) <= 25
    assert "trimmed to fit" in checked.reasons
