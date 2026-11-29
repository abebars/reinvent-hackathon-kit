"""Agent tools. Add a new tool module here and append it in main.py (or run the `add-agent-tool` Kiro skill)."""

from tools.device import TOOLS as DEVICE_TOOLS
from tools.ghost import TOOLS as GHOST_TOOLS

# Device tools are for the generic kit and the voice agent. The Ghost Channels agent uses GHOST_TOOLS only,
# so the model cannot send raw commands to the TV.
ALL_TOOLS = [*DEVICE_TOOLS]

__all__ = ["ALL_TOOLS", "DEVICE_TOOLS", "GHOST_TOOLS"]
