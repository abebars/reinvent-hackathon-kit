"""A last check on every ghost line before it reaches a public screen.

The prompt and Bedrock Guardrails come first. This catches what they miss, and always leaves something
funny and safe to show. See docs/demo-scenes.md.
"""

from __future__ import annotations

import re
import zlib
from dataclasses import dataclass, field

from cast import Ghost
from contract import MAX_TEXT_CHARS, MAX_WORDS

BLOCKED_WORDS = ("fuck", "shit", "bitch", "bastard", "asshole")
FALLBACK_LINES = (
    "The spirits mumble something unprintable. Moving on.",
    "I would answer, but my lawyer is also dead.",
    "That line was haunted away by the compliance department.",
)
MIN_QUESTION_WORDS = 3
_STAGE_DIRECTION = re.compile(r"\*[^*]{1,60}\*|\([^)]{1,60}\)|\[[^\]]{1,60}\]")
_EMOJI = re.compile("[\U0001f000-\U0001faff\u2600-\u27bf\ufe0f]")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


@dataclass
class Checked:
    text: str
    emotion: str
    asks: bool
    replaced: bool = False
    reasons: list[str] = field(default_factory=list)


def _fits(text: str) -> bool:
    return 0 < len(text) <= MAX_TEXT_CHARS and len(text.split()) <= MAX_WORDS


def _fallback(ghost: Ghost, reason: str) -> Checked:
    line = FALLBACK_LINES[zlib.crc32(ghost.id.encode()) % len(FALLBACK_LINES)]
    return Checked(line, ghost.default_emotion, asks=False, replaced=True, reasons=[reason])


def _spoken(text: str) -> str:
    """What a voice would actually say: no stage directions, markdown, hashtags or emoji."""
    text = _STAGE_DIRECTION.sub(" ", text)
    text = _EMOJI.sub("", text).replace("`", "").replace("#", "").replace(" & ", " and ")
    return " ".join(text.split())


def check_line(ghost: Ghost, emotion: str, text: str, asks: bool = False) -> Checked:
    """Return a line that is safe to send: short, clean, and with an emotion the ghost is allowed."""
    cleaned = " ".join(str(text or "").split())
    spoken = _spoken(cleaned)
    reasons: list[str] = ["removed stage directions or symbols"] if spoken != cleaned else []
    cleaned = spoken
    if not cleaned:
        return _fallback(ghost, "empty line")
    if any(word in cleaned.lower() for word in BLOCKED_WORDS):
        return _fallback(ghost, "blocked word")
    if not _fits(cleaned):
        sentences = _SENTENCE_END.split(cleaned)
        kept = ""
        question = sentences[-1]
        if asks and len(sentences) > 1 and question.endswith("?") and len(question.split()) >= MIN_QUESTION_WORDS:
            # Keep the question: it is what opens the reply window. Add the first sentence of the answer if it fits.
            if _fits(f"{sentences[0]} {question}"):
                kept = f"{sentences[0]} {question}"
            elif _fits(question):
                kept = question
        if not kept:
            for sentence in sentences:
                candidate = f"{kept} {sentence}".strip()
                if not _fits(candidate):
                    break
                kept = candidate
        if not kept:
            return _fallback(ghost, f"too long (over {MAX_WORDS} words)")
        cleaned = kept
        reasons.append("trimmed to fit")
    if emotion not in ghost.allowed_emotions:
        reasons.append(f"emotion {emotion!r} not allowed for {ghost.id}")
        emotion = ghost.default_emotion
    if asks and not cleaned.endswith("?"):
        reasons.append("asks without a question mark")
        asks = False
    if asks:
        *earlier, last = _SENTENCE_END.split(cleaned)
        if earlier and len(last.split()) < MIN_QUESTION_WORDS:  # a bare "Question?" tacked on the end
            cleaned = " ".join(earlier)
            reasons.append("dropped a stub question")
            asks = False
    return Checked(cleaned, emotion, bool(asks), replaced=False, reasons=reasons)
