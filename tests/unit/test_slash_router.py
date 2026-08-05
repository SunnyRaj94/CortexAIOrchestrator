from agent_studio.core.slash_router import (
    is_slash_command,
    parse_slash_command,
    execute_slash_command,
)


def test_is_slash_command():
    assert is_slash_command("/jira create --summary 'bug'") is True
    assert is_slash_command("hello world") is False


def test_parse_slash_command():
    cmd, args = parse_slash_command("/jira create --summary 'bug'")
    assert cmd == "jira"
    assert args["action"] == "create"


def test_execute_slash_command_validation_error():
    res = execute_slash_command("jira", {"action": "create"})
    assert res["status"] == "error"
    assert "Usage syntax:" in res["error_message"]
