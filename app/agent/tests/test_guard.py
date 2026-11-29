from cast import placeholder_cast
from guard import FALLBACK_LINES, check_line

GHOST = placeholder_cast()[0]


def test_a_clean_line_passes_unchanged():
    checked = check_line(GHOST, "smug", "A fine line, and a short one.")
    assert (checked.text, checked.emotion, checked.replaced, checked.reasons) == (
        "A fine line, and a short one.",
        "smug",
        False,
        [],
    )


def test_whitespace_is_tidied():
    assert check_line(GHOST, "smug", "  lots   of\n space ").text == "lots of space"


def test_a_long_line_is_trimmed_to_the_sentences_that_fit():
    long_second = " ".join(["word"] * 30) + "."
    checked = check_line(GHOST, "smug", f"Short first sentence. {long_second}")
    assert checked.text == "Short first sentence."
    assert "trimmed to fit" in checked.reasons
    assert not checked.replaced


def test_one_overlong_sentence_is_replaced_with_a_safe_line():
    checked = check_line(GHOST, "smug", " ".join(["word"] * 40))
    assert checked.replaced
    assert checked.text in FALLBACK_LINES
    assert checked.emotion == GHOST.default_emotion


def test_a_blocked_word_is_replaced():
    checked = check_line(GHOST, "smug", "Well, shit happens.")
    assert checked.replaced
    assert checked.text in FALLBACK_LINES


def test_an_empty_line_is_replaced():
    assert check_line(GHOST, "smug", "   ").replaced


def test_a_disallowed_emotion_falls_back_to_the_default():
    ghost = placeholder_cast()[0]
    checked = check_line(ghost, "furious", "Fine.")
    assert checked.emotion == ghost.default_emotion
    assert any("furious" in reason for reason in checked.reasons)


def test_asks_needs_a_question_mark():
    assert check_line(GHOST, "smug", "Who pays?", asks=True).asks is True
    checked = check_line(GHOST, "smug", "Someone pays.", asks=True)
    assert checked.asks is False
    assert "asks without a question mark" in checked.reasons


def test_the_fallback_is_the_same_for_the_same_ghost_and_never_asks():
    first = check_line(GHOST, "smug", "shit", asks=True)
    second = check_line(GHOST, "smug", "fuck")
    assert first.text == second.text
    assert first.asks is False
