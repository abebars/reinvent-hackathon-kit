import sys
from pathlib import Path

# The agent runs with app/agent as its root (that's how AgentCore packages it).
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
