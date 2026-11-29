"""The model sometimes calls ghost_say twice for one thought. The second call must not reach the screen."""

from cast import placeholder_cast
from director import plan_turn
from ghost_fakes import make_stage
from guard import check_line

LINE = "Spend it on tokens so I can stay in preview forever. Invoice by the token."


def test_the_same_line_twice_in_one_turn_is_sent_once():
    stage = make_stage()
    assert stage.say("ghost-a", "smug", LINE)["status"] == "sent"
    again = stage.say("ghost-a", "smug", LINE)
    assert again["status"] == "duplicate"
    assert len(stage.publisher.messages) == 1


def test_the_same_line_with_a_question_mark_or_extra_word_is_also_a_repeat():
    stage = make_stage()
    stage.say("ghost-a", "smug", LINE)
    assert stage.say("ghost-a", "smug", LINE[:-1] + "?", asks=True)["status"] == "duplicate"
    assert stage.say("ghost-a", "smug", LINE + " Question?", asks=True)["status"] == "duplicate"
    assert len(stage.publisher.messages) == 1


def test_a_different_ghost_may_say_the_same_words():
    stage = make_stage()
    stage.say("ghost-a", "smug", "Fair enough.")
    assert stage.say("ghost-b", "weary", "Fair enough.")["status"] == "sent"


def test_a_new_turn_may_say_the_line_again():
    stage = make_stage()
    stage.say("ghost-a", "smug", LINE)
    plan_turn({"prompt": "Ghosts, tell me again"}, "Ghosts, tell me again", "bee-1", stage)
    assert stage.say("ghost-a", "smug", LINE)["status"] == "sent"
    assert len(stage.publisher.messages) == 2


def test_a_different_line_from_the_same_ghost_is_fine():
    stage = make_stage()
    stage.say("ghost-a", "smug", "First thing.")
    assert stage.say("ghost-a", "smug", "A completely different second thing.")["status"] == "sent"


def test_a_bare_question_tacked_on_the_end_is_dropped():
    ghost = placeholder_cast()[0]
    checked = check_line(ghost, "smug", "I am the best dressed. My halo is durable. Question?", asks=True)
    assert checked.text == "I am the best dressed. My halo is durable."
    assert checked.asks is False
    assert "dropped a stub question" in checked.reasons


def test_a_real_question_at_the_end_is_kept():
    ghost = placeholder_cast()[0]
    checked = check_line(ghost, "smug", "Snacks, obviously. But who is paying for the snacks?", asks=True)
    assert checked.asks is True
    assert checked.text.endswith("snacks?")
