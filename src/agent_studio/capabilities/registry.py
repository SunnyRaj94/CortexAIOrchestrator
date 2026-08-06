from typing import Dict, List, Optional
from agent_studio.capabilities.base import Capability


class CapabilityRegistry:
    def __init__(self):
        self._capabilities: Dict[str, Capability] = {}

    def register(self, capability: Capability) -> None:
        self._capabilities[capability.id] = capability

    def get(self, capability_id: str) -> Optional[Capability]:
        if not capability_id:
            return None
        if capability_id in self._capabilities:
            return self._capabilities[capability_id]

        cid = capability_id.lower().replace("-", "_").replace(" ", "_")
        for k, v in self._capabilities.items():
            if k.lower().replace("-", "_").replace(" ", "_") == cid:
                return v
            if v.name.lower().replace("-", "_").replace(" ", "_") == cid:
                return v
        return None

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
