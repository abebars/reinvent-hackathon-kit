---
inclusion: fileMatch
fileMatchPattern: ["app/**/*.py"]
---

# Strands agent conventions

- Tools: `from strands import tool`; the docstring and `Args:` section are what the model sees, so write them for the model. Return plain JSON-able dicts or lists.
- Keep tools fast (< 2 s). The Alexa path has about 8 seconds end to end.
- Register tools in `app/agent/tools/__init__.py` (`ALL_TOOLS`). The voice agent shares the same list, so a new tool works in voice too.
- Test tools by calling `my_tool._tool_func(...)` with fake clients patched into the module.
- AWS clients: create lazily (see `tools/device.py::_client`) so tests can patch them.
- Payload parsing lives in `parse.py`; keep validation there.
- Local run: `agentcore dev` then `agentcore invoke --local --payload '{"prompt":"hi"}'`.
- Don't add a framework. If you need multi-agent, use Strands agents-as-tools.
