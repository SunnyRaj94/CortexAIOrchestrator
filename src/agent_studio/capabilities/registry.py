from typing import Dict, List, Optional
from agent_studio.capabilities.base import Capability


class CapabilityRegistry:
    def __init__(self):
        self._capabilities: Dict[str, Capability] = {}

    def register(self, capability: Capability) -> None:
        self._capabilities[capability.id] = capability

    def get(self, capability_id: str) -> Optional[Capability]:
        return self._capabilities.get(capability_id)

    def list_all(self) -> List[Capability]:
        return list(self._capabilities.values())

    def discover_formatted_prompt(self) -> str:
        lines = []
        for cap in self._capabilities.values():
            lines.append(
                f"- ID: {cap.id} | Type: {cap.type.value} | Name: {cap.name} | "
                f"Description: {cap.description} | Input Schema: {cap.input_schema} | Requires HITL: {cap.requires_hitl}"
            )
        return "\n".join(lines)



capability_registry = CapabilityRegistry()
