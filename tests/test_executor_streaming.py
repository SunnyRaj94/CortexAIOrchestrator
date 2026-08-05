import pytest
import asyncio
from agent_studio.agents.executor import SandboxedAgentExecutor
from agent_studio.core.config import load_yaml_config, settings


@pytest.mark.asyncio
async def test_executor_event_separation_and_agent_switch():
    config_path = settings.get_config_path("agents/research_agent.yaml")
    agent_cfg = load_yaml_config(config_path)
    executor = SandboxedAgentExecutor(agent_config=agent_cfg)

    events = []
    async for event_str in executor.run_stream(
        conversation_id="conv_test_stream_sep",
        user_input="/agent research_agent Say Hello",
    ):
        events.append(event_str)
        if "agent_finished" in event_str:
            break

    # Verify agent_response is emitted instead of agent_thinking for final user answer
    response_events = [e for e in events if '"event_type":"agent_response"' in e]
    assert len(response_events) > 0
    assert '"content":' in response_events[-1]
