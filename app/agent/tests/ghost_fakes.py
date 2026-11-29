"""Shared fakes for the ghost tests. No AWS."""

from cast import placeholder_cast
from publish import MemoryPublisher
from stage import Stage
from state import MemoryStateStore


class FakeSpeaker:
    def __init__(self, url="https://example.invalid/voice.mp3", fail=False):
        self.url = url
        self.fail = fail
        self.spoken = []

    def speak(self, ghost, text):
        self.spoken.append((ghost.id, text))
        if self.fail:
            raise OSError("polly is down")
        return self.url


def make_stage(speaker=None, **kwargs):
    """A stage with the placeholder cast, an in-memory publisher and an in-memory reply window."""
    stage = Stage(
        kwargs.pop("cast", placeholder_cast()),
        kwargs.pop("publisher", MemoryPublisher()),
        speaker or FakeSpeaker(),
        kwargs.pop("state", MemoryStateStore()),
        **kwargs,
    )
    return stage
