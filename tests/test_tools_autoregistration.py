import pytest
from agent_studio.capabilities.registry import capability_registry
from agent_studio.tools import register_all_builtins, WebSearchTool


def test_auto_registration():
    register_all_builtins()
    assert capability_registry.get("file_system") is not None
    assert capability_registry.get("shell_executor") is not None
    assert capability_registry.get("code_executor") is not None
    assert capability_registry.get("web_search") is not None


@pytest.mark.asyncio
async def test_web_search_capability():
    tool = WebSearchTool()
    assert tool.id == "web_search"
    assert tool.requires_hitl is True
