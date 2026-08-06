import pytest
from unittest.mock import AsyncMock, MagicMock
from agent_studio.runtime.domain.request import ExecutionRequest
from agent_studio.runtime.domain.plan import ExecutionPlan, StepDefinition
from agent_studio.runtime.domain.result import ExecutionResult
from agent_studio.runtime.pipeline.execution_processor import ExecutionProcessor
from agent_studio.runtime.pipeline.response_synthesizer import ResponseSynthesizer

@pytest.mark.asyncio
async def test_execution_and_response_synthesis():
    async def mock_execute_plan(plan, context):
        yield {"event": "capability_completed", "task_id": "s1", "result": "Search result data"}

    engine_mock = MagicMock()
    engine_mock.execute_plan = mock_execute_plan

    exec_proc = ExecutionProcessor(engine=engine_mock)
    req = ExecutionRequest(conversation_id="c1", session_id="s1", run_id="r1", query="search")
    plan = ExecutionPlan(plan_id="p1", steps=[StepDefinition(step_id="s1", tool_name="search")])
    
    result = await exec_proc.process(request=req, plan=plan, event_bus=None)
    assert result.success is True
    assert len(result.step_results) == 1

    llm_mock = MagicMock()
    llm_mock.ainvoke = AsyncMock(return_value=MagicMock(content="Synthesized response"))
    synth = ResponseSynthesizer(llm=llm_mock)
    resp = await synth.process(request=req, plan=plan, result=result, event_bus=None)
    assert resp.content == "Synthesized response"
