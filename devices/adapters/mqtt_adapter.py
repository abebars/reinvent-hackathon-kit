"""MQTT adapter for AWS IoT Core: dev boards, Raspberry Pi, Greengrass devices.

Uses MQTT over TLS on port 8883 by default, or WebSockets on 443 when the venue blocks 8883
(--port 443 uses ALPN "x-amzn-mqtt-ca"). Certificates come from devices/iot/provision.sh.

    python -m devices.adapters.mqtt_adapter --device board-1 --endpoint <ats-endpoint> --certs devices/iot/certs/board-1
"""

from __future__ import annotations

import argparse
import json
import ssl
from pathlib import Path

from devices.adapters.base import TOPIC_PREFIX, Command, DeviceAdapter


class MqttAdapter(DeviceAdapter):
    def __init__(self, device_id: str, endpoint: str, cert_dir: Path, port: int = 8883):
        super().__init__(device_id)
        import paho.mqtt.client as mqtt  # imported lazily so other adapters don't need it

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=device_id)
        context = ssl.create_default_context(cafile=str(cert_dir / "AmazonRootCA1.pem"))
        context.load_cert_chain(str(cert_dir / "device.pem.crt"), str(cert_dir / "private.pem.key"))
        if port == 443:
            context.set_alpn_protocols(["x-amzn-mqtt-ca"])
        self.client.tls_set_context(context)
        self.client.on_message = self._on_message
        self.endpoint, self.port = endpoint, port

    def send(self, command: Command) -> None:
        # TODO(game day): drive the real hardware (GPIO, display, speaker...).
        print(f"[{self.device_id}] {command.action}: {command.params}", flush=True)

    def report(self, kind: str, data: dict | None = None, ask_agent: bool = False, prompt: str | None = None) -> dict:
        body = {"kind": kind, "data": data or {}}
        self.client.publish(f"{TOPIC_PREFIX}/events/{self.device_id}", json.dumps(body), qos=1)
        if ask_agent and self.api_url:  # MQTT rule only stores events; ask the agent over HTTP
            return super().report(kind, data, ask_agent=True, prompt=prompt)
        return {"ok": True}

    def _on_message(self, _client, _userdata, message) -> None:
        try:
            self.handle_raw(json.loads(message.payload))
        except (ValueError, KeyError) as err:
            print(f"[{self.device_id}] bad command: {err}", flush=True)

    def run(self) -> None:
        self.client.connect(self.endpoint, self.port, keepalive=60)
        self.client.subscribe(f"{TOPIC_PREFIX}/commands/{self.device_id}", qos=1)
        print(f"[{self.device_id}] connected to {self.endpoint}:{self.port}")
        self.report("device.online", {})
        self.client.loop_forever()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", required=True)
    parser.add_argument("--endpoint", required=True, help="aws iot describe-endpoint --endpoint-type iot:Data-ATS")
    parser.add_argument("--certs", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8883, choices=[8883, 443])
    args = parser.parse_args()
    MqttAdapter(args.device, args.endpoint, args.certs, args.port).run()


if __name__ == "__main__":
    main()
