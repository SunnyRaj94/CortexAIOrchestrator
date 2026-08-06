import pytest
from agent_studio.core.slash_commands import slash_registry


def test_agent_command_parsing_and_handling():
    cmd_name, args = slash_registry.parse("/agent research_agent what is python?")
    assert cmd_name == "/agent"

    cmd = slash_registry.get(cmd_name)
    assert cmd is not None
    assert cmd.name == "/agent"
    assert cmd.needs_llm is True

    context = {"registry": slash_registry}
    result = cmd.handler(args, context)
    assert isinstance(result, dict)
    assert result["target_agent"] == "research_agent"
    assert "user_message" in result
    assert result["user_message"] == "what is python?"


def test_agents_plural_delegation_with_args():
    # If user types plural /agents research_agent message, it should delegate to agent run
    cmd_name, args = slash_registry.parse(
        "/agents research_agent what is the weather in Delhi?"
    )
    assert cmd_name == "/agents"

    cmd = slash_registry.get(cmd_name)
    context = {"registry": slash_registry}
    result = cmd.handler(args, context)
    assert isinstance(result, dict)
    assert result["target_agent"] == "research_agent"
    assert result["user_message"] == "what is the weather in Delhi?"


@pytest.mark.asyncio
async def test_slash_processor_target_agent_execution_plan():
    from agent_studio.runtime.pipeline.slash_processor import SlashProcessor
    from agent_studio.runtime.domain.request import ExecutionRequest

    sp = SlashProcessor()
    req = ExecutionRequest(
        conversation_id="conv_1",
        session_id="ses_1",
        run_id="run_1",
        query="/agents rag_agent what are the number of docs i have ?",
    )

    plan = await sp.process(req)
    assert plan is not None
    assert plan.is_slash_command is False
    assert len(plan.steps) == 1
    assert plan.steps[0].tool_name == "rag_agent"
    assert plan.steps[0].tool_input == {"query": "what are the number of docs i have ?"}
    assert req.query == "what are the number of docs i have ?"

