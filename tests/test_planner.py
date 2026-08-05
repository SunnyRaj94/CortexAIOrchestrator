import pytest
from agent_studio.agents.planner.schemas import ExecutionPlan, ExecutionTask
from agent_studio.agents.planner.agent import PlannerAgent
from agent_studio.capabilities.registry import capability_registry


@pytest.mark.asyncio
async def test_planner_schema():
    task = ExecutionTask(
        id="task_1",
        title="Search web",
        description="Search for python news",
        capability_id="web_search",
        capability_type="tool",
        inputs={"query": "python news"},
    )
    plan = ExecutionPlan(
        goal="Fetch news",
        intent="Information Retrieval",
        needs_hitl=False,
        tasks=[task],
        expected_output="Summary of news",
    )
    assert plan.goal == "Fetch news"
    assert len(plan.tasks) == 1
