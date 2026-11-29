"""Every example and interruption line in a character file must pass the same check the live agent applies."""

import re

import pytest
from cast import load_cast
from guard import check_line

CAST = load_cast()
LINE = re.compile(r'^- (?:.*?: )?"(.+)"\s*$')


def _lines(ghost):
    section = ""
    for raw in ghost.bible.splitlines():
        if raw.startswith("## "):
            section = raw[3:].strip().lower()
        elif section.startswith(("example lines", "interrupts")) and (match := LINE.match(raw)):
            yield match.group(1)


def test_the_cast_is_defined():
    assert {g.id for g in CAST} >= {"boo-launch", "lagatha", "ghary"}


@pytest.mark.parametrize("ghost", CAST, ids=lambda g: g.id)
def test_every_example_and_interruption_line_is_safe_and_short(ghost):
    lines = list(_lines(ghost))
    assert len(lines) >= 4, "each character file needs examples and interruptions"
    for line in lines:
        checked = check_line(ghost, ghost.default_emotion, line)
        assert not checked.replaced, f"{ghost.id}: replaced by the guard: {line!r}"
        assert not checked.reasons, f"{ghost.id}: {checked.reasons}: {line!r}"


@pytest.mark.parametrize("ghost", CAST, ids=lambda g: g.id)
def test_the_character_file_names_its_id_and_emotions(ghost):
    assert f"`ghostId: {ghost.id}`" in ghost.bible
    for emotion in ghost.allowed_emotions:
        assert emotion in ghost.bible, f"{ghost.id}: no guidance for {emotion}"
