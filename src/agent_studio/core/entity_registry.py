from pathlib import Path
from typing import Dict, Any, List, Optional
from agent_studio.core.config import settings, load_yaml_config

class DynamicEntityRegistry:
    def get_agents(self) -> List[Dict[str, Any]]:
        agents_dir = Path("configs") / settings.APP_ENV / "agents"
        agents = []
        if agents_dir.exists():
            for f in sorted(agents_dir.glob("*.yaml")):
                cfg = load_yaml_config(f)
                agents.append({
                    "name": f.stem,
                    "description": cfg.get("description", "Agent configuration"),
                    "type": "agent",
                    "usage": f"/agent {f.stem} <message> or /{f.stem} <message>"
                })
        return agents

    def get_tools(self) -> List[Dict[str, Any]]:
        from agent_studio.tools.web_search import CustomWebSearchTool
        t = CustomWebSearchTool()
        return [{
            "name": t.name,
            "description": t.description,
            "type": "tool",
            "usage": f"/{t.name} <query>"
        }]

    def get_mcps(self) -> List[Dict[str, Any]]:
        from agent_studio.providers.mcp.mcp_manager import mcp_manager
        servers = list(mcp_manager.servers.keys()) if hasattr(mcp_manager, "servers") else []
        return [{
            "name": s,
            "description": "Active MCP server",
            "type": "mcp",
            "usage": f"/mcp {s} <args>"
        } for s in servers]

    def lookup_entity(self, name: str) -> Optional[Dict[str, Any]]:
        name_clean = name.lower().lstrip("/")
        all_entities = self.get_agents() + self.get_tools() + self.get_mcps()
        matches = [e for e in all_entities if e["name"].lower() == name_clean]
        if len(matches) > 1:
            raise ValueError(f"Name collision detected: '{name_clean}' matches multiple entities ({[m['type'] for m in matches]}).")
        return matches[0] if matches else None

entity_registry = DynamicEntityRegistry()
