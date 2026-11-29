import pytest
from scenes import classify, utterance_from

LINES = [
    ("I call upon the ghosts here present.", False, "summon"),
    ("i call upon the spirits", False, "summon"),
    ("Summon the ghosts", False, "summon"),
    ("Introduce yourself, ghosts.", False, "introduce"),
    ("Tell us about yourselves", False, "introduce"),
    ("Ghosts, what is the winner of this team going to spend their money on?", False, "question"),
    ("Ghosts, which of you is the best dressed?", False, "question"),
    ("What is on the ghost channel tonight?", False, "question"),  # not a summon
    ("A very large team dinner, obviously.", True, "answer"),
    ("Hey, I'm not answering that. I'm the one asking the questions here.", True, "decline"),
    ("Hey, I'm not answering that.", False, "decline"),
    ("Let's move on", True, "decline"),
    ("Introduce yourselves", True, "introduce"),  # an explicit command beats the reply window
]


@pytest.mark.parametrize(("text", "awaiting", "scene"), LINES)
def test_classify(text, awaiting, scene):
    assert classify(text, awaiting) == scene


def test_utterance_from_a_direct_field():
    assert utterance_from({"utterance": "  Hello ghosts  ", "prompt": "ignored"}) == "Hello ghosts"


def test_utterance_from_the_handlers_wrapped_prompt():
    wrapped = 'Someone near the Bee said: "Ghosts, tell me a joke". Answer as the right ghost and show it on firetv-1.'
    assert utterance_from({"prompt": wrapped}) == "Ghosts, tell me a joke"


def test_utterance_from_a_plain_prompt_and_bad_input():
    assert utterance_from({"prompt": "just text"}) == "just text"
    assert utterance_from({}) == ""
    assert utterance_from("nope") == ""
