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
