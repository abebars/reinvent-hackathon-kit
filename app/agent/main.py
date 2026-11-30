import asyncio
from functools import lru_cache

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from director import plan_turn
from history import trim_history
from memory.session import get_memory_session_manager
from model.load import load_model
from parse import parse_payload
from prompts import system_prompt
from stage import get_stage
from strands import Agent
from strands.agent.conversation_manager.null_conversation_manager import NullConversationManager
from strands.types.exceptions import MaxTokensReachedException
from tools import GHOST_TOOLS

# The Ghost Channels agent acts only through the ghost tools (see tools/ghost.py and docs/agent-skeleton.md).
tools = list(GHOST_TOOLS)


_turn_locks: dict[str, asyncio.Lock] = {}


def _make_conversation_manager():
    return NullConversationManager()


@lru_cache(maxsize=128)
def _get_agent(session_id: str, actor_id: str) -> Agent:
    """Given a session_id and actor_id, return or construct the corresponding Strands agent.
    Note: caching helps avoid repeated identity fetches on non-bedrock model loads
    and supports in-memory session management for local dev."""
    return Agent(
        model=load_model(),
        session_manager=get_memory_session_manager(session_id, actor_id),
        conversation_manager=_make_conversation_manager(),
        system_prompt=system_prompt(),
        tools=tools,
    )


def _text_event(text: str) -> dict:
    """The same event shape the model stream produces, so the handler can read the reply."""
    return {"event": {"contentBlockDelta": {"delta": {"text": text}}}}


def _turn_lock(session_id: str) -> asyncio.Lock:
    """The handler starts the agent for each Bee line on its own, so two lines can arrive together. Take turns."""
    return _turn_locks.setdefault(session_id, asyncio.Lock())


def create_app():
    app = BedrockAgentCoreApp()
    log = app.logger

    @app.entrypoint
    async def invoke(payload, context):
        log.info("Invoking Agent.....")

        session_id = getattr(context, "session_id", None) or "default-session"
        prompt, actor_id = parse_payload(payload)

        async with _turn_lock(session_id):
            agent_input = prompt
            if isinstance(prompt, str):  # a plain line from the Bee or the fallback page: work out the scene
                turn = plan_turn(payload, prompt, actor_id, get_stage())
                log.info(f"scene={turn.scene} awaiting_reply={turn.awaiting} fast={turn.fast_reply is not None}")
                if turn.fast_reply is not None:  # the ghosts were summoned without calling the model
                    yield _text_event(turn.fast_reply)
                    return
                agent_input = turn.prompt

            log.info(f"Invoking with session_id={session_id} and actor_id={actor_id}")
            agent = _get_agent(session_id, actor_id)
            agent.messages[:] = trim_history(agent.messages)  # a long saved session must not slow the show

            try:
                async for event in agent.stream_async(agent_input):
                    if not isinstance(event, dict) or "event" not in event:
                        continue
                    cbs = event["event"].get("contentBlockStart")
                    if cbs is not None and not cbs.get("start"):
                        continue
                    yield event
            except MaxTokensReachedException:  # the lines already sent stand; do not fail the whole call
                log.warning("the model hit its token limit; stopping this turn")
                yield _text_event("The ghosts have said their piece.")

    return app


app = create_app()
if __name__ == "__main__":
    app.run()
