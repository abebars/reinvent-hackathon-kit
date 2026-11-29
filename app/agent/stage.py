"""The stage: what the agent can make the ghosts do. Every message is built and checked with contract.py.

The tools in tools/ghost.py are thin wrappers over this class, so the logic is easy to test with fakes.
"""

from __future__ import annotations

import logging
import os

import contract
from cast import Ghost, load_cast_or_placeholders
from guard import check_line
from publish import Publisher, default_publisher
from speaker import SPEAKER_ERRORS, Speaker, default_speaker
from state import REPLY_WINDOW_SECONDS, StateStore, default_state_store

log = logging.getLogger(__name__)


class Stage:
    def __init__(
        self,
        cast: list[Ghost],
        publisher: Publisher,
        speaker: Speaker,
        state: StateStore,
        *,
        device_id: str = "firetv-1",
        actor_id: str = "bee-1",
        asset_base: str = "",
        placeholders: bool = False,
    ) -> None:
        self.cast = cast
        self.publisher = publisher
        self.speaker = speaker
        self.state = state
        self.device_id = device_id
        self.actor_id = actor_id  # set for each turn, so the reply window belongs to whoever is talking
        self.asset_base = asset_base.rstrip("/")
        self.placeholders = placeholders
        self._said: list[tuple[str, str]] = []  # (ghost id, normalised line) said in this turn
        self.scene = ""  # the current scene, set by the director
        self._lines = 0  # lines sent so far this turn

    def ghost(self, ghost_id: str) -> Ghost | None:
        return next((g for g in self.cast if g.id == ghost_id), None)

    def begin_turn(self) -> None:
        """A new presenter line starts a new turn. Lines said before it may be said again."""
        self._said = []
        self._lines = 0

    @staticmethod
    def _norm(text: str) -> str:
        return " ".join("".join(c.lower() if c.isalnum() else " " for c in text).split())

    def _is_repeat(self, ghost_id: str, text: str) -> bool:
        """The same ghost saying the same line again in one turn, or the same line with a little added or dropped
        (a '?' on the end, a tacked-on word). The model sometimes calls ghost_say twice for one thought."""
        new = self._norm(text)
        return any(
            g == ghost_id and (new == old or new.startswith(old) or old.startswith(new)) for g, old in self._said
        )

    def _line_budget(self) -> int | None:
        """How many ghost lines a scene may have. It stops the model rambling on, or looping on a retry."""
        if self.scene == "introduce":
            return len(self.cast)
        return {"question": 1, "answer": 3, "decline": 2}.get(self.scene)

    def roster(self) -> list[dict]:
        return [g.summary() for g in self.cast]

    def _image_url(self, ghost: Ghost) -> str:
        url = ghost.image_url
        return f"{self.asset_base}{url}" if self.asset_base and url.startswith("/") else url

    def _send(self, ghost: Ghost, params: dict) -> dict:
        """Build the envelope, validate it, and publish it. Raises ValueError if the message is invalid."""
        message = contract.envelope(self.device_id, "ghost", params)
        problems = contract.validate(message, ghost.allowed_emotions)
        if problems:
            raise ValueError("; ".join(problems))
        self.publisher.publish(message)
        return message

    def summon(self, ghost_ids: list[str] | None = None) -> dict:
        """Make the ghosts appear on screen. All of them, or just the ones listed. Only in the summon scene: an "appear"
        after a question would hide it from the reply window, and a ghost that speaks appears by itself anyway."""
        if self.scene not in ("", "summon"):
            return {
                "status": "stop",
                "note": "The ghosts are already on stage. Do not summon them again. Use ghost_say to make one speak.",
            }
        wanted = [g for g in self.cast if not ghost_ids or g.id in ghost_ids]
        if not wanted:
            return {"status": "error", "error": f"no such ghosts. On stage: {[g.id for g in self.cast]}"}
        for ghost in wanted:
            params = contract.ghost_params(
                "appear", ghost.id, ghost.default_emotion, name=ghost.name, image_url=self._image_url(ghost)
            )
            self._send(ghost, params)
        return {"status": "sent", "ghosts": [g.id for g in wanted]}

    def say(self, ghost_id: str, emotion: str, text: str, asks: bool = False) -> dict:
        """Make one ghost speak a line, with a voice if one is set up. The line is checked first."""
        ghost = self.ghost(ghost_id)
        if ghost is None:
            return {"status": "error", "error": f"unknown ghost {ghost_id!r}. On stage: {[g.id for g in self.cast]}"}
        checked = check_line(ghost, emotion, text, asks)
        if self._is_repeat(ghost.id, checked.text):
            return {
                "status": "duplicate",
                "ghostId": ghost.id,
                "note": "That ghost already said this line in this turn, so it was not sent again. Finish now.",
            }
        limit = self._line_budget()
        if limit is not None and self._lines >= limit:
            return {
                "status": "stop",
                "note": "This turn already has all the lines it needs, so this one was not sent. Stop now: call no "
                "more tools and finish with a few words.",
            }
        audio_url = None
        try:
            audio_url = self.speaker.speak(ghost, checked.text)
        except SPEAKER_ERRORS as err:  # a missing voice must never stop the show: send the text alone
            log.warning("voice failed for %s: %s", ghost.id, err)
        params = contract.ghost_params(
            "talk",
            ghost.id,
            checked.emotion,
            name=ghost.name,
            image_url=self._image_url(ghost),
            text=checked.text,
            audio_url=audio_url,
            asks=checked.asks,
            listen_ms=REPLY_WINDOW_SECONDS * 1000 if checked.asks else None,
            voice=ghost.voice_hint(),
        )
        try:
            self._send(ghost, params)
        except ValueError as err:
            return {"status": "error", "error": f"the message was invalid and was not sent: {err}"}
        self._said.append((ghost.id, self._norm(checked.text)))
        self._lines += 1
        if checked.asks:
            self.state.open_reply_window(self.actor_id, ghost.id)
        result = {
            "status": "sent",
            "ghostId": ghost.id,
            "emotion": checked.emotion,
            "asks": checked.asks,
            "voice": audio_url is not None,
        }
        if checked.replaced or checked.reasons:
            result["note"] = "; ".join(checked.reasons) + (
                " (line replaced with a safe one)" if checked.replaced else ""
            )
        return result


_stage: Stage | None = None


def build_default_stage() -> Stage:
    cast, placeholders = load_cast_or_placeholders()
    if placeholders:
        log.warning("No ghosts are defined in app/agent/ghosts/ghosts.json: using placeholder ghosts")
    return Stage(
        cast,
        default_publisher(),
        default_speaker(),
        default_state_store(),
        device_id=os.getenv("DEVICE_ID", "firetv-1"),
        asset_base=os.getenv("ASSET_BASE_URL", ""),
        placeholders=placeholders,
    )


def get_stage() -> Stage:
    global _stage
    if _stage is None:
        _stage = build_default_stage()
    return _stage


def configure(stage: Stage | None) -> None:
    """Replace the stage (tests), or pass None to rebuild it from the environment next time."""
    global _stage
    _stage = stage
