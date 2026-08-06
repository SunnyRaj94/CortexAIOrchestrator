from agent_studio.core.entity_registry import DynamicEntityRegistry


def test_entity_registry_discovery():
    registry = DynamicEntityRegistry()
    agents = registry.get_agents()
    tools = registry.get_tools()
    assert isinstance(agents, list)
    assert isinstance(tools, list)
    assert any(a["name"] == "research_agent" for a in agents)


def test_entity_registry_lookup():
    registry = DynamicEntityRegistry()
    entity = registry.lookup_entity("research_agent")
    assert entity is not None
    assert entity["type"] == "agent"
