"""Live voice agent: speech-to-speech with Amazon Nova Sonic through Strands BidiAgent.

Same tools and prompt as the text agent, so voice and text behave the same.

Run on a laptop (mic + speaker), with AWS credentials and Nova Sonic access enabled:
    cd app/voice && uv run voice_agent.py            # or: python voice_agent.py
    VOICE=tiffany python voice_agent.py              # pick another voice

This is the "wow" path for a device with a mic and speaker. To serve it from AgentCore Runtime
over WebSocket, see the `voice-on-agentcore` Kiro skill.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

# Reuse the text agent's tools and prompt.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent"))

from prompts import system_prompt  # noqa: E402
from strands.bidi import BidiAgent  # noqa: E402
from strands.bidi.io import AudioIO, ConsoleIO  # noqa: E402
from strands.bidi.models.bedrock import BedrockNovaSonicModel  # noqa: E402
from tools import ALL_TOOLS  # noqa: E402

NOVA_SONIC_MODEL_ID = os.getenv("NOVA_SONIC_MODEL_ID", "amazon.nova-2-5-sonic")


def build_agent() -> BidiAgent:
    model = BedrockNovaSonicModel(
        model_id=NOVA_SONIC_MODEL_ID,
        region=os.getenv("AWS_REGION", "us-east-1"),
        voice=os.getenv("VOICE", "matthew"),
    )
    return BidiAgent(model=model, tools=list(ALL_TOOLS), system_prompt=system_prompt())


async def main() -> None:
    agent = build_agent()
    audio = AudioIO()
    console = ConsoleIO()
    await agent.run(inputs=[audio.input(), console.input()], outputs=[audio.output(), console.output()])


if __name__ == "__main__":
    asyncio.run(main())
