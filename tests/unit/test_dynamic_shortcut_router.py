from agent_studio.core.slash_router import execute_slash_command


def test_shortcut_agent_execution():
    res = execute_slash_command("research_agent", {"action": "what is weather"})
    assert res["status"] == "success"
    assert "research_agent" in res["data"]["result"]


def test_shortcut_unknown_fast_path_error():
    res = execute_slash_command("unknown_xyz", {})
    assert res["status"] == "error"
    assert "Unknown slash command or entity '/unknown_xyz'" in res["error_message"]
    assert "Run `/help`" in res["error_message"]
