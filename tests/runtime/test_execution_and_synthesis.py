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
        yield {
            "event": "capability_completed",
            "task_id": "s1",
            "result": "Search result data",
        }

    engine_mock = MagicMock()
    engine_mock.execute_plan = mock_execute_plan

    exec_proc = ExecutionProcessor(engine=engine_mock)
    req = ExecutionRequest(
        conversation_id="c1", session_id="s1", run_id="r1", query="search"
    )
    plan = ExecutionPlan(
        plan_id="p1", steps=[StepDefinition(step_id="s1", tool_name="search")]
    )

    result = await exec_proc.process(request=req, plan=plan, event_bus=None)
    assert result.success is True
    assert len(result.step_results) == 1

    llm_mock = MagicMock()
    llm_mock.ainvoke = AsyncMock(return_value=MagicMock(content="Synthesized response"))
    synth = ResponseSynthesizer(llm=llm_mock)
    resp = await synth.process(request=req, plan=plan, result=result, event_bus=None)
    assert resp.content == "Synthesized response"


@pytest.mark.asyncio
async def test_execution_processor_hitl_event_formatting():
    async def mock_execute_plan_hitl(plan, context):
        yield {
            "event": "hitl_request",
            "request_id": "req_test123",
            "task_id": "task_web_search",
            "capability": "web_search",
            "inputs": {"query": "who is our president"},
            "prompt": "Authorize execution of Web Search Tool",
        }

    engine_mock = MagicMock()
    engine_mock.execute_plan = mock_execute_plan_hitl

    exec_proc = ExecutionProcessor(engine=engine_mock)
    req = ExecutionRequest(
        conversation_id="c1", session_id="s1", run_id="r1", query="who is our president"
    )
    plan = ExecutionPlan(
        plan_id="p1", steps=[StepDefinition(step_id="s1", tool_name="web_search")]
    )

    published_events = []
    event_bus_mock = MagicMock()

    async def capture_publish(evt):
        published_events.append(evt)

    event_bus_mock.publish = capture_publish

    result = await exec_proc.process(request=req, plan=plan, event_bus=event_bus_mock)
    assert len(published_events) == 1
    hitl_evt = published_events[0]
    assert hitl_evt.event_type == "hitl_request"
    assert hitl_evt.status == "waiting_hitl"
    assert hitl_evt.event_id == "req_test123"
    assert hitl_evt.payload["hitl_id"] == "req_test123"
    assert hitl_evt.payload["prompt"] == "Authorize execution of Web Search Tool"
