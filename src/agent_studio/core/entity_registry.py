from typing import Dict, Any, List, Optional
from agent_studio.capabilities.registry import capability_registry
from agent_studio.capabilities.base import CapabilityType


class DynamicEntityRegistry:
    def get_agents(self) -> List[Dict[str, Any]]:
        caps = capability_registry.list_all()
        return [
            {
                "name": c.id,
                "description": c.description,
                "type": "agent",
                "usage": f"/agent {c.id} <message> or /{c.id} <message>",
            }
            for c in caps
            if c.type == CapabilityType.AGENT
        ]

    def get_tools(self) -> List[Dict[str, Any]]:
        caps = capability_registry.list_all()
        return [
            {
                "name": c.id,
                "description": c.description,
                "type": "tool",
                "usage": f"/{c.id} <args>",
            }
            for c in caps
            if c.type == CapabilityType.TOOL
        ]

    def get_mcps(self) -> List[Dict[str, Any]]:
        from agent_studio.providers.mcp.mcp_manager import mcp_manager

        servers = (
            list(mcp_manager.servers.keys()) if hasattr(mcp_manager, "servers") else []
        )
        return [
            {
                "name": s,
                "description": "Active MCP server",
                "type": "mcp",
                "usage": f"/mcp {s} <args>",
            }
            for s in servers
        ]

    def lookup_entity(self, name: str) -> Optional[Dict[str, Any]]:
        name_clean = name.lower().lstrip("/")
        all_entities = self.get_agents() + self.get_tools() + self.get_mcps()
        matches = [e for e in all_entities if e["name"].lower() == name_clean]
        if len(matches) > 1:
            raise ValueError(
                f"Name collision detected: '{name_clean}' matches multiple entities ({[m['type'] for m in matches]})."
            )
        return matches[0] if matches else None


entity_registry = DynamicEntityRegistry()
