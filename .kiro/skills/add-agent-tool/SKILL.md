---
name: add-agent-tool
description: Add a new capability (tool) to the Strands agent with a test. Use when the agent needs to call an API, read data, control something or take a new action.
---

# Add an agent tool

1. Create `app/agent/tools/<area>.py`. Write a `@tool` function:
   - Name is a verb (`book_slot`, `read_sensor`).
   - Docstring first line says when to use it; `Args:` explains each parameter for the model.
   - Return a small JSON-able dict. Raise `ValueError` on bad input.
   - Create AWS clients lazily in a module-level cache so tests can patch them.
2. Export a `TOOLS` list from the module and add it to `ALL_TOOLS` in `app/agent/tools/__init__.py`.
3. If it needs AWS access, grant it in `agentcore/cdk/lib/cdk-stack.ts` with the narrowest helper (`agent.grantRead(table)`, `agent.grant([...], [arn])`) and pass names via `agent.addEnvironmentVariable`.
4. Add `app/agent/tests/test_<area>.py` using fakes (see `test_device_tools.py`). No live AWS calls.
5. `make test`. Then mention the new tool in `prompts.py` RULES only if the model needs a hint about when to use it.
