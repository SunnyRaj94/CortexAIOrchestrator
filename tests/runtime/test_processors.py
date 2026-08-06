import pytest
from unittest.mock import AsyncMock, MagicMock
from agent_studio.runtime.domain.request import ExecutionRequest
from agent_studio.runtime.pipeline.slash_processor import SlashProcessor
from agent_studio.runtime.pipeline.planner_processor import PlannerProcessor
from agent_studio.agents.planner.schemas import (
    ExecutionPlan as PlannerPlan,
    ExecutionTask,
)


@pytest.mark.asyncio
async def test_slash_processor_help_command():
    proc = SlashProcessor()
    req = ExecutionRequest(
        conversation_id="c1",
        session_id="s1",
        run_id="r1",
        query="/help",
        metadata={"raw_user_input": "/help"},
    )
    plan = await proc.process(req)
    assert plan is not None
    assert plan.is_slash_command is True
    assert plan.slash_response is not None


@pytest.mark.asyncio
async def test_planner_processor_generation():
    task = ExecutionTask(
        id="step_1",
        title="search",
        description="search web",
        capability_id="web_search",
        capability_type="tool",
        inputs={"query": "test"},
    )
    planner_mock = MagicMock()
    planner_mock.generate_plan = AsyncMock(
        return_value=PlannerPlan(
            goal="test", intent="test", tasks=[task], expected_output="output"
        )
    )
    proc = PlannerProcessor(planner_agent=planner_mock)
    req = ExecutionRequest(
        conversation_id="c1", session_id="s1", run_id="r1", query="search python"
    )
    plan = await proc.process(req, event_bus=None)
    assert plan.is_slash_command is False
    assert len(plan.steps) == 1
    assert plan.steps[0].tool_name == "web_search"
