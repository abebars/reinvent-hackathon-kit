"""HTTP polling adapter: the boring pipe that works on anything that can make HTTPS calls.

Template for a new device: copy this file, rename the class, and replace send().

    HACKKIT_API_URL=https://... python -m devices.adapters.http_adapter --device laptop-1
"""

from __future__ import annotations

import argparse
import time

from devices.adapters.base import Command, DeviceAdapter


class HttpPollingAdapter(DeviceAdapter):
    """Polls GET /commands and prints them. Replace send() with real device calls."""

    def send(self, command: Command) -> None:
        # TODO(game day): drive the real device here.
        print(f"[{self.device_id}] {command.action}: {command.params}", flush=True)

    def poll_once(self) -> list[Command]:
        result = self._get(f"/commands?deviceId={self.device_id}")
        handled = []
        for raw in result.get("commands", []):
            command = self.handle_raw(raw)
            if command:
                handled.append(command)
        return handled

    def run(self, interval: float = 1.0) -> None:
        print(f"[{self.device_id}] polling {self.api_url} every {interval}s. Ctrl+C to stop.")
        while True:
            try:
                self.poll_once()
            except Exception as err:  # noqa: BLE001 - keep the demo loop alive
                print(f"[{self.device_id}] poll failed: {err}", flush=True)
            time.sleep(interval)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", default="laptop-1")
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--say", help="report an utterance to the agent and print its reply, then exit")
    args = parser.parse_args()
    adapter = HttpPollingAdapter(args.device)
    if args.say:
        print(adapter.report("user.said", {"text": args.say}, ask_agent=True, prompt=args.say).get("reply"))
        return
    adapter.run(args.interval)


if __name__ == "__main__":
    main()
