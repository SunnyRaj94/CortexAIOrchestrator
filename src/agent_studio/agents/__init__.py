from typing import Dict, Any
from pathlib import Path
from agent_studio.capabilities.base import Capability, CapabilityType
from agent_studio.capabilities.registry import capability_registry
from agent_studio.core.config import settings, load_yaml_config


class SubAgentCapability(Capability):
    type: CapabilityType = CapabilityType.AGENT

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        if self.id == "research_agent":
            from agent_studio.agents.research import ResearchAgent

            agent = ResearchAgent()
            query = inputs.get("query", "")
            depth = inputs.get("depth", "simple")
            output_file = inputs.get("output_file")
            return await agent.execute_research(
                query=query, depth=depth, output_file=output_file
            )
        elif self.id in ("rag_agent", "ragagent"):
            from agent_studio.agents.rag import RagAgent

            agent = RagAgent()
            query = inputs.get("query", "")
            user_conf = context.get("user_confirmation") if context else None
            res = agent.process_query(query, user_confirmation=user_conf)
            return {
                "status": "success",
                "agent": "RagAgent",
                "output": res,
            }

        return {
            "status": "success",
            "agent": self.name,
            "output": f"Executed sub-agent {self.name} with {inputs}",
        }


def register_all_agents() -> None:
    """Discover agent YAML configs and register them into capability_registry."""
    agents_dir = settings.get_config_path("agents")
    if agents_dir.exists():
        for f in sorted(agents_dir.glob("*.yaml")):
            try:
                cfg = load_yaml_config(f).get("agent", {})
                agent_name = cfg.get("name", f.stem)
                description = cfg.get("description", f"Sub-agent {agent_name}")
                capability_registry.register(
                    SubAgentCapability(
                        id=f.stem,
                        name=agent_name,
                        description=description,
                        input_schema={
                            "query": "Input user prompt string for subagent (required)"
                        },
                        requires_hitl=False,
                    )
                )
            except Exception:
                pass


__all__ = ["SubAgentCapability", "register_all_agents"]
