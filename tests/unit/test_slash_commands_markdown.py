from agent_studio.core.slash_commands import slash_registry


def test_agents_markdown_table_output():
    cmd = slash_registry.get("/agents")
    res = cmd.handler("", {"registry": slash_registry})
    payload_text = res[0]["payload"]["text"]
    assert "| Agent Name | Description | Direct Usage |" in payload_text


def test_tools_markdown_table_output():
    cmd = slash_registry.get("/tools")
    res = cmd.handler("", {"registry": slash_registry})
    payload_text = res[0]["payload"]["text"]
    assert "| Tool Name | Capability Description | Direct Usage |" in payload_text
