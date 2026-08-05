"""Tests for slash command registry."""

import pytest
from agent_studio.core.slash_commands import slash_registry


def test_help_command_exists():
    cmd = slash_registry.get("/help")
    assert cmd is not None
    assert cmd.needs_llm is False


def test_help_alias():
    cmd = slash_registry.get("/?")
    assert cmd is not None
    assert cmd.name == "/help"


def test_all_direct_commands_registered():
    for name in ["/agents", "/tools", "/mcp", "/status", "/clear", "/history"]:
        cmd = slash_registry.get(name)
        assert cmd is not None, f"Command {name} not registered"
        assert cmd.needs_llm is False


def test_all_llm_commands_registered():
    for name in ["/summarize", "/explain", "/tldr"]:
        cmd = slash_registry.get(name)
        assert cmd is not None, f"Command {name} not registered"
        assert cmd.needs_llm is True


def test_parse_slash_command():
    cmd_name, args = slash_registry.parse("/explain Python")
    assert cmd_name == "/explain"
    assert args == "Python"


def test_parse_no_slash():
    cmd_name, args = slash_registry.parse("hello world")
    assert cmd_name is None
    assert args == "hello world"


def test_parse_command_no_args():
    cmd_name, args = slash_registry.parse("/help")
    assert cmd_name == "/help"
    assert args == ""


def test_help_handler_returns_events():
    cmd = slash_registry.get("/help")
    events = cmd.handler("", {"registry": slash_registry, "messages": []})
    assert isinstance(events, list)
    assert len(events) > 0
    assert events[0]["event_type"] == "system_message"
    assert "/help" in events[0]["payload"]["text"]


def test_status_handler_returns_events():
    cmd = slash_registry.get("/status")
    events = cmd.handler("", {"registry": slash_registry, "messages": []})
    assert isinstance(events, list)
    assert events[0]["payload"]["data"]["env"] is not None


def test_clear_handler_returns_clear_event():
    cmd = slash_registry.get("/clear")
    events = cmd.handler("", {"registry": slash_registry, "messages": []})
    assert events[0]["event_type"] == "clear_conversation"


def test_explain_handler_rewrites_prompt():
    cmd = slash_registry.get("/explain")
    result = cmd.handler("asyncio", {"registry": slash_registry, "messages": []})
    assert isinstance(result, str)
    assert "asyncio" in result


def test_unknown_command_parse():
    cmd_name, args = slash_registry.parse("/nonexistent")
    assert cmd_name == "/nonexistent"
    assert slash_registry.get(cmd_name) is None
