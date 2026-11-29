"""The cast of ghosts: loaded from app/agent/ghosts/, or placeholders until the team picks the real ones."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

GHOSTS_DIR = Path(__file__).resolve().parent / "ghosts"
_HIDDEN_SECTIONS = ("example lines", "interrupts")
PLACEHOLDER_EMOTIONS = ("neutral", "delighted", "smug", "indignant", "sulking", "flustered", "weary", "scheming")


@dataclass(frozen=True)
class Ghost:
    id: str
    name: str
    title: str
    image_url: str
    voice: dict
    default_emotion: str
    allowed_emotions: tuple[str, ...]
    bible: str = ""

    def summary(self) -> dict:
        """What the model sees when it asks who is on stage."""
        return {
            "ghostId": self.id,
            "name": self.name,
            "title": self.title,
            "defaultEmotion": self.default_emotion,
            "allowedEmotions": list(self.allowed_emotions),
        }

    def prompt_text(self) -> str:
        """The character file without its example and interruption lines. They set the style, but the model copies
        them word for word if it can see them, so it never sees them."""
        kept, hidden = [], False
        for raw in self.bible.splitlines():
            if raw.startswith("## "):
                hidden = raw[3:].strip().lower().startswith(_HIDDEN_SECTIONS)
            if not hidden:
                kept.append(raw)
        return "\n".join(kept).strip()

    def voice_hint(self) -> dict | None:
        """The `voice` hint for the TV (see docs/ws-contract.md), from this ghost's voice entry."""
        hint = {
            key: self.voice[key] for key in ("voiceId", "locale", "rate", "pitch") if self.voice.get(key) is not None
        }
        return hint or None


def load_cast(directory: Path = GHOSTS_DIR) -> list[Ghost]:
    """The ghosts in ghosts.json, each with its character file. An empty list until the team adds ghosts."""
    try:
        registry = json.loads((directory / "ghosts.json").read_text()).get("ghosts", [])
    except (OSError, json.JSONDecodeError):
        return []
    cast = []
    for entry in registry:
        bible_file = directory / f"{entry['id']}.md"
        cast.append(
            Ghost(
                id=entry["id"],
                name=entry.get("name", entry["id"]),
                title=entry.get("title", ""),
                image_url=entry.get("imageUrl", f"/ghosts/{entry['id']}.png"),
                voice=entry.get("voice", {}),
                default_emotion=entry.get("defaultEmotion", "neutral"),
                allowed_emotions=tuple(entry.get("allowedEmotions") or ("neutral",)),
                bible=bible_file.read_text() if bible_file.is_file() else "",
            )
        )
    return cast


def placeholder_cast() -> list[Ghost]:
    """Three generic ghosts, so the whole pipeline runs before the real ghosts exist. Never for the demo."""
    spec = [
        ("ghost-a", "Ghost A", "dry and pompous, speaks in old-fashioned phrases", "smug", "Amy"),
        ("ghost-b", "Ghost B", "a weary office worker who talks in meeting jargon", "weary", "Matthew"),
        ("ghost-c", "Ghost C", "nervous, over-apologises, and is secretly the funniest", "flustered", "Brian"),
    ]
    return [
        Ghost(
            id=ghost_id,
            name=name,
            title="Placeholder ghost",
            image_url=f"/ghosts/{ghost_id}.png",
            voice={"provider": "polly", "voiceId": voice, "engine": "neural"},
            default_emotion=default,
            allowed_emotions=PLACEHOLDER_EMOTIONS,
            bible=f"# {name}\n\nA placeholder ghost: {trait}. Add real ghosts in app/agent/ghosts/ghosts.json.\n",
        )
        for ghost_id, name, trait, default, voice in spec
    ]


def load_cast_or_placeholders(directory: Path = GHOSTS_DIR) -> tuple[list[Ghost], bool]:
    """(the cast, True if these are placeholders)."""
    cast = load_cast(directory)
    return (cast, False) if cast else (placeholder_cast(), True)


def load_context(directory: Path = GHOSTS_DIR) -> str:
    """The stage setting shared by every ghost (AWS re:Invent, the humour guide)."""
    try:
        return (directory / "context.md").read_text()
    except OSError:
        return ""
