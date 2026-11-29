"""Which scene of the demo is this? Decided in code, so it is fast and predictable.

The scenes are in docs/demo-scenes.md: summon, introduce, question, answer, decline.
"""

from __future__ import annotations

import re

SUMMON = re.compile(
    r"\bcall(ing)? (up)?on (the )?(ghosts?|spirits?)\b"
    r"|\b(summon|come forth|awaken|show yourselves?|reveal yourselves?)\b",
    re.I,
)
INTRODUCE = re.compile(
    r"\b(introduce (yourself|yourselves)|who are you|tell us (about )?(yourself|yourselves))\b", re.I
)
DECLINE = re.compile(
    r"\b(not answering|won'?t answer|will not answer|not going to answer|no comment|none of your business"
    r"|i'?m the one (asking|who asks)|next question|moving on|let'?s move on|skip that)\b",
    re.I,
)
# The device API handler wraps the Bee line in a sentence (services/device_api/handler.py, from_bee). There are two
# shapes: a line with a wake word, and the first line after a ghost asked a question (the reply window). The handler
# can wrap the whole thing again, so these search inside the prompt and do not need it to start a certain way.
WAKE_PROMPT = re.compile(r'said: "(.*?)"\. Answer as', re.S)
REPLY_PROMPT = re.compile(r"answered the ghost'?s question: \"(.*?)\"\. React as", re.S)


def parse_prompt(payload: dict) -> tuple[str, str | None]:
    """(the presenter's words, how the handler woke the agent).

    The second part is "wake" (a line with a wake word), "reply" (the handler says this line answers a ghost's
    question) or None (a direct call with no handler sentence around it).
    """
    if not isinstance(payload, dict):
        return "", None
    direct = payload.get("utterance")
    prompt = payload.get("prompt")
    kind = None
    text = direct.strip() if isinstance(direct, str) else ""
    if isinstance(prompt, str):
        reply = REPLY_PROMPT.search(prompt)
        wake = None if reply else WAKE_PROMPT.search(prompt)
        if reply:
            kind, text = "reply", text or reply.group(1).strip()
        elif wake:
            kind, text = "wake", text or wake.group(1).strip()
        elif not text:
            text = prompt.strip()
    return text, kind


def utterance_from(payload: dict) -> str:
    """The presenter's words: payload["utterance"] if the handler sends it, else unwrapped from the prompt."""
    return parse_prompt(payload)[0]


def classify(text: str, awaiting_reply: bool) -> str:
    """One of: summon, introduce, question, answer, decline.

    A decline phrase always wins. Otherwise a reply window means the presenter is answering a ghost.
    """
    if DECLINE.search(text):
        return "decline"
    if SUMMON.search(text):
        return "summon"
    if INTRODUCE.search(text):
        return "introduce"
    return "answer" if awaiting_reply else "question"
