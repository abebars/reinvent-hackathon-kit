"""Plan one turn: which scene is this, and does it need the model at all?

Deciding the scene in code keeps it fast and predictable. Summoning the ghosts does not need a model, so
that scene is answered straight away. This is a pure function over a Stage, so it is tested without AWS.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from prompts import turn_prompt
from scenes import classify, parse_prompt
from stage import Stage


@dataclass
class Turn:
    scene: str
    utterance: str
    awaiting: bool
    asker: str | None = None
    fast_reply: str | None = None  # set when the turn was handled without the model
    prompt: str | None = None  # what to send the model otherwise


def plan_turn(payload: dict, prompt: object, actor_id: str, stage: Stage) -> Turn:
    """Classify the presenter's line, close any reply window, and handle the fast scenes."""
    utterance, kind = parse_prompt(payload)
    utterance = utterance or (prompt if isinstance(prompt, str) else "")
    stage.actor_id = actor_id
    stage.begin_turn()
    window = stage.state.reply_window(actor_id)
    asker = window["ghostId"] if window else None
    # The handler decides when a line answers a ghost (it has the timeline), so its word wins: a line it woke with a
    # wake word is a fresh request, and one it woke as a reply is an answer. Direct calls fall back to our own window.
    awaiting = kind == "reply" or (kind is None and window is not None)
    scene = classify(utterance, awaiting)
    stage.state.close_reply_window(actor_id)  # a ghost that asks again opens a new one
    stage.scene = scene
    if scene == "summon":
        result = stage.summon()
        return Turn(scene, utterance, awaiting, asker, fast_reply=f"Summoned: {', '.join(result.get('ghosts', []))}")
    ask_back = os.getenv("ASK_BACK", "1") != "0"  # every question gets a question back, unless ASK_BACK=0
    return Turn(scene, utterance, awaiting, asker, prompt=turn_prompt(scene, utterance, asker, ask_back))
