import pytest
from langchain_core.messages import HumanMessage
from agent_studio.runtime.domain.request import ExecutionRequest, AttachmentContext
from agent_studio.runtime.domain.plan import ExecutionPlan, StepDefinition
from agent_studio.runtime.domain.result import ExecutionResult, StepResult
from agent_studio.runtime.domain.response import AgentResponse


def test_domain_models_instantiation():
    req = ExecutionRequest(
        conversation_id="conv_123",
        session_id="ses_123",
        run_id="run_123",
        query="Hello",
        attachments=[
            AttachmentContext(file_id="f1", path="/tmp/a.txt", content="sample")
        ],
        chat_history=[HumanMessage(content="Hi")],
        metadata={"agent_name": "TestAgent"},
    )
    assert req.conversation_id == "conv_123"

    plan = ExecutionPlan(
        plan_id="plan_1",
        steps=[
            StepDefinition(
                step_id="s1", tool_name="web_search", tool_input={"query": "test"}
            )
        ],
        is_slash_command=False,
    )
    assert len(plan.steps) == 1

    res = ExecutionResult(
        run_id="run_123",
        step_results=[StepResult(step_id="s1", output="search results", success=True)],
        success=True,
    )
    assert res.success is True

    resp = AgentResponse(content="Done", artifacts=[], metadata={})
    assert resp.content == "Done"
