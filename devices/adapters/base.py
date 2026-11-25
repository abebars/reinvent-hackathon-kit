"""The device adapter contract.

Every device family gets one small adapter that implements two things:

    send(command)        do what the agent asked (speak, show, light up...)
    on_event(handler)    report what the device sensed, by calling report()

Agent -> device: commands arrive over MQTT (hackkit/commands/<deviceId>) or by polling
GET /commands?deviceId=<id>. Device -> agent: report() posts to POST /events, optionally asking the
agent to respond.

On game day, copy http_adapter.py, rename it after the device, and fill in send().
"""

from __future__ import annotations

import abc
import json
import os
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

TOPIC_PREFIX = os.getenv("TOPIC_PREFIX", "hackkit")


@dataclass
class Command:
    id: str
    device_id: str
    action: str
    params: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict) -> Command:
        return cls(
            id=str(raw.get("id", "")),
            device_id=str(raw.get("deviceId", "")),
            action=str(raw.get("action", "")),
            params=dict(raw.get("params") or {}),
        )


EventHandler = Callable[[str, dict], None]


class DeviceAdapter(abc.ABC):
    """Base class for every device family."""

    def __init__(self, device_id: str, api_url: str | None = None):
        self.device_id = device_id
        self.api_url = (api_url or os.getenv("HACKKIT_API_URL", "")).rstrip("/")
        if self.api_url and not self.api_url.startswith("https://"):
            raise ValueError("HACKKIT_API_URL must be an https:// URL")
        self._handlers: list[EventHandler] = []

    # --- the two things every adapter implements -------------------------------------------------
    @abc.abstractmethod
    def send(self, command: Command) -> None:
        """Make the device do what the agent asked."""

    def on_event(self, handler: EventHandler) -> None:
        """Register a local listener for what this device senses."""
        self._handlers.append(handler)

    # --- shared plumbing --------------------------------------------------------------------------
    def report(self, kind: str, data: dict | None = None, ask_agent: bool = False, prompt: str | None = None) -> dict:
        """Tell the cloud something happened. With ask_agent=True the agent reacts to it."""
        data = data or {}
        for handler in self._handlers:
            handler(kind, data)
        body: dict[str, Any] = {"deviceId": self.device_id, "kind": kind, "data": data, "askAgent": ask_agent}
        if prompt:
            body["prompt"] = prompt
        return self._post("/events", body)

    def _post(self, path: str, body: dict) -> dict:
        if not self.api_url:
            raise RuntimeError("Set HACKKIT_API_URL (the ApiUrl stack output)")
        req = urllib.request.Request(  # noqa: S310 - https enforced in __init__
            f"{self.api_url}{path}",
            data=json.dumps(body).encode(),
            headers={"content-type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - URL comes from our own stack output
            return json.loads(resp.read() or b"{}")

    def _get(self, path: str) -> dict:
        if not self.api_url:
            raise RuntimeError("Set HACKKIT_API_URL (the ApiUrl stack output)")
        with urllib.request.urlopen(f"{self.api_url}{path}", timeout=30) as resp:  # noqa: S310
            return json.loads(resp.read() or b"{}")

    def handle_raw(self, raw: dict) -> Command | None:
        """Route a raw command dict to send(), ignoring ones meant for other devices."""
        command = Command.from_dict(raw)
        if command.device_id and command.device_id != self.device_id:
            return None
        self.send(command)
        return command
