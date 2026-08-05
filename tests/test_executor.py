import pytest
from agent_studio.agents.executor import SandboxedAgentExecutor


@pytest.mark.asyncio
async def test_executor_initialization():
    config = {
        "agent": {
            "name": "Orchestrator",
            "model": {"model_id": "gpt-4o-mini", "temperature": 0.0},
        }
    }
    executor = SandboxedAgentExecutor(config)
    assert executor.name == "Orchestrator"
    assert hasattr(executor, "planner")
    assert executor.planner is not None
