"""The ghost tools: the only way the agent affects the screen. Thin wrappers over stage.Stage."""

from __future__ import annotations

from stage import get_stage
from strands import tool


@tool
def list_ghosts() -> list[dict]:
    """List the ghosts on stage: their ids, names, titles and the emotions each is allowed to show."""
    return get_stage().roster()


@tool
def summon_ghosts(ghost_ids: list[str] | None = None) -> dict:
    """Make ghosts appear on the TV. Only when the presenter calls on the ghosts (the summon scene), never to answer.

    Args:
        ghost_ids: Which ghosts to summon, by id. Leave empty to summon every ghost.
    """
    return get_stage().summon(ghost_ids)


@tool
def ghost_say(ghost_id: str, emotion: str, text: str, asks: bool = False) -> dict:
    """Make one ghost speak a line on the TV, in its own voice. This is how you answer anyone.

    The line is checked first: it must be 25 words or fewer, clean for a public livestream, and the emotion
    must be one the ghost is allowed to show (see list_ghosts). Unsafe lines are replaced with a harmless one.

    Args:
        ghost_id: The ghost who speaks, from list_ghosts.
        emotion: How the ghost looks and sounds for this line, from that ghost's allowed emotions.
        text: What the ghost says. 25 words or fewer, funny, in the ghost's own voice.
        asks: True if the ghost ends by asking the presenter a short question. The text must end with a question mark.
    """
    return get_stage().say(ghost_id, emotion, text, asks)


TOOLS = [list_ghosts, summon_ghosts, ghost_say]
