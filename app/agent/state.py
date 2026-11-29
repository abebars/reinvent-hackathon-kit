"""The reply window: after a ghost asks the presenter a question, the next line is the answer.

The presenter's answer has no wake word, so the window tells the system to listen. It is stored in the shared
table so the device API handler (piece 2) can read the same item: pk "state#<actorId>", sk "reply-window",
with `until` (epoch ms) and `ghostId`. Documented in docs/agent-skeleton.md.
"""

from __future__ import annotations

import time
from typing import Protocol

REPLY_WINDOW_SECONDS = 45


def now_ms() -> int:
    return int(time.time() * 1000)


class StateStore(Protocol):
    def open_reply_window(self, actor_id: str, ghost_id: str, seconds: int = REPLY_WINDOW_SECONDS) -> None: ...

    def close_reply_window(self, actor_id: str) -> None: ...

    def reply_window(self, actor_id: str) -> dict | None:
        """{"ghostId", "until"} while a window is open, else None."""
        ...


class MemoryStateStore:
    """For tests and local runs. Not shared between processes."""

    def __init__(self) -> None:
        self.windows: dict[str, dict] = {}

    def open_reply_window(self, actor_id: str, ghost_id: str, seconds: int = REPLY_WINDOW_SECONDS) -> None:
        self.windows[actor_id] = {"ghostId": ghost_id, "until": now_ms() + seconds * 1000}

    def close_reply_window(self, actor_id: str) -> None:
        self.windows.pop(actor_id, None)

    def reply_window(self, actor_id: str) -> dict | None:
        window = self.windows.get(actor_id)
        return window if window and window["until"] >= now_ms() else None


class DynamoStateStore:
    """The shared table, so the handler Lambda can see the same window."""

    def _table(self):
        from tools import device  # noqa: PLC0415 - imported late to avoid a circular import

        return device._client("table")

    @staticmethod
    def _key(actor_id: str) -> dict:
        return {"pk": f"state#{actor_id}", "sk": "reply-window"}

    def open_reply_window(self, actor_id: str, ghost_id: str, seconds: int = REPLY_WINDOW_SECONDS) -> None:
        item = {**self._key(actor_id), "until": now_ms() + seconds * 1000, "ghostId": ghost_id}
        self._table().put_item(Item={**item, "ttl": int(time.time()) + seconds + 3600})

    def close_reply_window(self, actor_id: str) -> None:
        self._table().delete_item(Key=self._key(actor_id))

    def reply_window(self, actor_id: str) -> dict | None:
        item = self._table().get_item(Key=self._key(actor_id)).get("Item")
        if not item or int(item["until"]) < now_ms():
            return None
        return {"ghostId": item.get("ghostId"), "until": int(item["until"])}


def default_state_store() -> StateStore:
    from tools import device  # noqa: PLC0415

    return DynamoStateStore() if device.TABLE_NAME else MemoryStateStore()
