import pytest
from agent_studio.core.entity_registry import DynamicEntityRegistry
from agent_studio.tools import register_all_builtins
from agent_studio.agents import register_all_agents

def test_entity_registry_uses_capabilities():
    register_all_builtins()
    register_all_agents()
    
    registry = DynamicEntityRegistry()
    agents = registry.get_agents()
    tools = registry.get_tools()
    
    agent_names = [a["name"] for a in agents]
    tool_names = [t["name"] for t in tools]
    
    assert "research_agent" in agent_names or "planner_agent" in agent_names
    assert "file_system" in tool_names
    assert "shell_executor" in tool_names
