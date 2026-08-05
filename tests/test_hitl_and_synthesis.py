import pytest
import asyncio
from agent_studio.orchestrator.engine import ExecutionEngine
from agent_studio.agents.planner.schemas import ExecutionPlan, ExecutionTask
from agent_studio.capabilities.registry import capability_registry
from agent_studio.tools.file_system import FileSystemTool

@pytest.mark.asyncio
async def test_hitl_pause_and_resume():
    fs = FileSystemTool(requires_hitl=True)
    capability_registry.register(fs)
    
    plan = ExecutionPlan(
        goal="Test write",
        intent="Testing",
        needs_hitl=True,
        tasks=[
            ExecutionTask(
                id="task_1",
                title="Write file",
                description="Write test file",
                capability_id="file_system",
                capability_type="tool",
                inputs={"action": "write", "path": "/tmp/test.txt", "content": "hi"},
                requires_hitl=True
            )
        ],
        expected_output="Done"
    )
    
    engine = ExecutionEngine()
    gen = engine.execute_plan(plan, context={})
    
    # First event should be hitl_request
    event1 = await anext(gen)
    assert event1["event"] == "hitl_request"
    assert "request_id" in event1
