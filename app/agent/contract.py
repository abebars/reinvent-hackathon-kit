"""The Ghost Channels message contract, agent side (version 1). The spec is docs/ws-contract.md.

Build every message with these functions and `validate` it before sending. The TV side is
devices/vega/app/src/protocol.ts, and both are tested against the samples in contracts/ws/.
"""

from __future__ import annotations

import itertools
import re
import threading
import time
import uuid
from collections.abc import Iterable
from typing import Any

CONTRACT_VERSION = 1
ACTIONS = ("ghost", "theme", "nudge_cursor", "flicker", "policy", "clear")
GHOST_STATES = ("appear", "talk", "idle", "leave")
MAX_WORDS = 25
MAX_TEXT_CHARS = 200

_GHOST_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
_ASSET_URL = re.compile(r"^(https?://|/)")
_HTTP_URL = re.compile(r"^https?://")
# Presigned S3 URLs carry a signature and, from a role, a session token: often 1,500 to 3,000 characters.
AUDIO_URL_MAX = 4096
_LOCALE = re.compile(r"^[a-z]{2,3}-[A-Z]{2}$")

_counter = itertools.count(1)
_lock = threading.Lock()


def next_seq() -> int:
    """A number that goes up for every message this agent sends."""
    with _lock:
        return next(_counter)


def envelope(
    device_id: str,
    action: str,
    params: dict,
    *,
    seq: int | None = None,
    ts: int | None = None,
    message_id: str | None = None,
) -> dict:
    """Wrap params in the standard envelope."""
    return {
        "v": CONTRACT_VERSION,
        "id": message_id or uuid.uuid4().hex[:16],
        "seq": next_seq() if seq is None else seq,
        "ts": int(time.time() * 1000) if ts is None else ts,
        "deviceId": device_id,
        "action": action,
        "params": params,
    }


def ghost_params(
    state: str,
    ghost_id: str,
    emotion: str,
    *,
    name: str | None = None,
    image_url: str | None = None,
    text: str | None = None,
    audio_url: str | None = None,
    asks: bool = False,
    listen_ms: int | None = None,
    duration_ms: int | None = None,
    voice: dict | None = None,
) -> dict:
    """The params of a `ghost` message. Only the fields you give are included."""
    params: dict[str, Any] = {"state": state, "ghostId": ghost_id, "emotion": emotion}
    optional = {
        "name": name,
        "imageUrl": image_url,
        "text": text,
        "audioUrl": audio_url,
        "listenMs": listen_ms,
        "durationMs": duration_ms,
        "voice": voice,
    }
    params.update({key: value for key, value in optional.items() if value is not None})
    if asks:
        params["asks"] = True
    return params


# ---- validation --------------------------------------------------------------------------------


def _is_int(value: Any, low: int | None = None, high: int | None = None) -> bool:
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return (low is None or value >= low) and (high is None or value <= high)


def _is_str(value: Any, low: int = 1, high: int = 1000) -> bool:
    return isinstance(value, str) and low <= len(value) <= high


def _validate_ghost(params: dict, emotions: set[str] | None) -> list[str]:
    errors = []
    state = params.get("state")
    if state not in GHOST_STATES:
        errors.append(f"params.state must be one of {GHOST_STATES}")
    ghost_id = params.get("ghostId")
    if not (isinstance(ghost_id, str) and _GHOST_ID.match(ghost_id)):
        errors.append("params.ghostId must be lowercase letters, digits and '-' (up to 40)")
    emotion = params.get("emotion")
    if not _is_str(emotion, 1, 30):
        errors.append("params.emotion is required")
    elif emotions is not None and emotion not in emotions:
        errors.append(f"params.emotion {emotion!r} is not in the emotion list")
    if "name" in params and not _is_str(params["name"], 1, 60):
        errors.append("params.name must be 1 to 60 characters")
    for key in ("imageUrl",):
        if key in params and not (_is_str(params[key], 1, 500) and _ASSET_URL.match(params[key])):
            errors.append(f"params.{key} must be an https URL or a path starting with '/'")
    audio = params.get("audioUrl")
    if "audioUrl" in params and not (_is_str(audio, 1, AUDIO_URL_MAX) and _HTTP_URL.match(audio)):
        errors.append("params.audioUrl must be an http(s) URL")
    if "text" in params:
        text = params["text"]
        if not _is_str(text, 1, MAX_TEXT_CHARS):
            errors.append(f"params.text must be 1 to {MAX_TEXT_CHARS} characters")
        elif len(text.split()) > MAX_WORDS:
            errors.append(f"params.text must be {MAX_WORDS} words or fewer")
    if "voice" in params:
        errors.extend(_validate_voice(params["voice"]))
    if "asks" in params and not isinstance(params["asks"], bool):
        errors.append("params.asks must be true or false")
    if "listenMs" in params and not _is_int(params["listenMs"], 5000, 120000):
        errors.append("params.listenMs must be an integer from 5000 to 120000")
    if "durationMs" in params and not _is_int(params["durationMs"], 1000, 30000):
        errors.append("params.durationMs must be an integer from 1000 to 30000")
    if state == "appear":
        errors.extend(f"params.{key} is required for appear" for key in ("name", "imageUrl") if key not in params)
    if state == "talk":
        errors.extend(f"params.{key} is required for talk" for key in ("name", "imageUrl", "text") if key not in params)
    return errors


def _validate_voice(voice: Any) -> list[str]:
    if not isinstance(voice, dict):
        return ["params.voice must be an object"]
    errors = []
    if "voiceId" in voice and not _is_str(voice["voiceId"], 1, 40):
        errors.append("params.voice.voiceId must be 1 to 40 characters")
    if "locale" in voice and not (isinstance(voice["locale"], str) and _LOCALE.match(voice["locale"])):
        errors.append("params.voice.locale must look like en-GB")
    for key in ("rate", "pitch"):
        value = voice.get(key)
        if key in voice and (isinstance(value, bool) or not isinstance(value, int | float) or not 0.5 <= value <= 2):
            errors.append(f"params.voice.{key} must be a number from 0.5 to 2")
    return errors


def _validate_policy(params: dict) -> list[str]:
    errors = []
    if params.get("decision") not in ("ALLOW", "DENY"):
        errors.append("params.decision must be ALLOW or DENY")
    for key, high in (("tool", 60), ("rule", 160), ("requestId", 100)):
        if not _is_str(params.get(key), 1, high):
            errors.append(f"params.{key} is required (1 to {high} characters)")
    if "ghostId" in params and not (isinstance(params["ghostId"], str) and _GHOST_ID.match(params["ghostId"])):
        errors.append("params.ghostId is not a valid ghost id")
    if "holdMs" in params and not _is_int(params["holdMs"], 2000, 15000):
        errors.append("params.holdMs must be an integer from 2000 to 15000")
    return errors


def validate(message: Any, emotions: Iterable[str] | None = None) -> list[str]:
    """Return a list of problems. An empty list means the message is valid.

    Pass `emotions` (the names in contracts/emotions.json) to also check the emotion name.
    """
    if not isinstance(message, dict):
        return ["message must be a JSON object"]
    errors = []
    if message.get("v") != CONTRACT_VERSION:
        errors.append(f"v must be {CONTRACT_VERSION}")
    if not _is_str(message.get("id"), 8, 64):
        errors.append("id must be a string of 8 to 64 characters")
    if "seq" in message and not _is_int(message["seq"], 0):
        errors.append("seq must be a non-negative integer")
    if not _is_int(message.get("ts"), 0):
        errors.append("ts must be a non-negative integer (milliseconds)")
    if not _is_str(message.get("deviceId"), 1, 64):
        errors.append("deviceId is required")
    action = message.get("action")
    if action not in ACTIONS:
        errors.append(f"action must be one of {ACTIONS}")
    params = message.get("params")
    if not isinstance(params, dict):
        return [*errors, "params must be an object"]
    emotion_set = set(emotions) if emotions is not None else None
    if action == "ghost":
        errors.extend(_validate_ghost(params, emotion_set))
    elif action == "theme":
        for key in ("background", "accent"):
            if key in params and not _is_str(params[key], 1, 30):
                errors.append(f"params.{key} must be 1 to 30 characters")
        if not ("background" in params or "accent" in params):
            errors.append("params needs background or accent")
    elif action == "nudge_cursor":
        if not _is_int(params.get("durationMs"), 500, 10000):
            errors.append("params.durationMs must be an integer from 500 to 10000")
    elif action == "flicker":
        if not _is_int(params.get("durationMs"), 200, 5000):
            errors.append("params.durationMs must be an integer from 200 to 5000")
    elif action == "policy":
        errors.extend(_validate_policy(params))
    elif action == "clear" and params:
        errors.append("params must be empty for clear")
    return errors
