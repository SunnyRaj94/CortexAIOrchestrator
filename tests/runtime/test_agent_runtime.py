import pytest
from agent_studio.runtime.agent_runtime import AgentRuntime


@pytest.mark.asyncio
async def test_agent_runtime_slash_command_stream():
    runtime = AgentRuntime(
        agent_config={
            "agent": {"name": "TestAgent", "model": {"model_id": "gpt-4o-mini"}}
        }
    )
    events = []
    async for sse_chunk in runtime.run_stream(
        conversation_id="conv_test", user_input="/help"
    ):
        events.append(sse_chunk)

    assert len(events) > 0
    assert any("agent_started" in e for e in events)
    assert any("agent_completed" in e for e in events)


@pytest.mark.asyncio
async def test_agent_runtime_target_agent_slash_command_execution():
    runtime = AgentRuntime(
        agent_config={
            "agent": {"name": "ResearchAgent", "model": {"model_id": "gpt-4o-mini"}}
        }
    )
    events = []
    async for sse_chunk in runtime.run_stream(
        conversation_id="conv_rag_test",
        user_input="/agents rag_agent how many docs we have in the index ?",
    ):
        events.append(sse_chunk)

    assert len(events) > 0
    assert any("agent_started" in e for e in events)
    assert any("agent_completed" in e for e in events)
    # Ensure capability_started or capability_finished occurred for rag_agent
    assert any("rag_agent" in e or "ChromaDB" in e or "Collection" in e for e in events)

