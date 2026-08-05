import pytest
import asyncio
import json
from unittest.mock import AsyncMock, patch
from langchain_core.messages import AIMessage
from agent_studio.agents.executor import SandboxedAgentExecutor
from agent_studio.core.config import load_yaml_config, settings
from agent_studio.core.hitl import hitl_manager


@pytest.mark.asyncio
async def test_web_search_hitl_flow():
    # Clear hitl manager state
    hitl_manager.pending_requests.clear()

    # Load ResearchAgent config
    config_path = settings.get_config_path("agents/research_agent.yaml")
    agent_cfg = load_yaml_config(config_path)

    executor = SandboxedAgentExecutor(agent_config=agent_cfg)

    # Mock LLM response to return a tool call to 'web_search' instead of reaching OpenAI API
    mock_response = AIMessage(
        content="I will search the web for FastAPI on Bing.",
        tool_calls=[
            {
                "name": "web_search",
                "args": {"query": "fastapi"},
                "id": "call_123",
                "type": "tool_call",
            }
        ],
    )
    # We mock ainvoke to return the tool call, then a second response for final result
    mock_final = AIMessage(content="Here are the results for FastAPI.")

    # We patch ainvoke on the ChatOpenAI or executor's bound model
    # ChatOpenAI with bound tools is a RunnableBinding
    from langchain_core.runnables import RunnableBinding

    async_mock_ainvoke = AsyncMock(side_effect=[mock_response, mock_final])

    with patch.object(RunnableBinding, "ainvoke", async_mock_ainvoke):
        # We will simulate a run stream request
        stream_generator = executor.run_stream(
            conversation_id="conv_test_123", user_input="search for fastapi on bing"
        )

        events_received = []

        async def consume_stream():
            async for sse_event in stream_generator:
                lines = sse_event.strip().split("\n")
                for line in lines:
                    if line.startswith("data:"):
                        data_str = line[5:].strip()
                        payload = json.loads(data_str)
                        events_received.append(payload)

        consume_task = asyncio.create_task(consume_stream())

        # Wait until hitl request is logged in registry
        request_id = None
        for _ in range(30):
            await asyncio.sleep(0.1)
            if hitl_manager.pending_requests:
                request_id = list(hitl_manager.pending_requests.keys())[0]
                break

        assert (
            request_id is not None
        ), "Web search tool execution did not trigger a HITL request wait condition."

        # Verify the request payload inside registry
        req = hitl_manager.get_request(request_id)
        assert req["tool_name"] == "web_search"
        assert req["args"] == {"query": "fastapi"}

        # Mock actual search call return value
        executor.tools_map["web_search"]._arun = AsyncMock(
            return_value="FastAPI is a modern web framework."
        )

        hitl_manager.resolve_request(request_id, approved=True)

        # Wait for the consume loop to complete
        await consume_task

        # Verify completion events
        types = [evt["event_type"] for evt in events_received]
        if "exception" in types:
            exception_evt = next(
                evt for evt in events_received if evt["event_type"] == "exception"
            )
            print("EXCEPTION DETECTED:", exception_evt["payload"])
        assert "agent_started" in types
        assert "agent_thinking" in types
        assert "tool_started" in types
        assert "agent_finished" in types
