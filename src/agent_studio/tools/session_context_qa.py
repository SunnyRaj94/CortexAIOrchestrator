from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType


class SessionContextQATool(Capability):
    id: str = "session_context_qa"
    name: str = "Session Context QA Tool"
    description: str = (
        "Answers user questions directly using attached document context and in-memory chat history."
    )
    type: CapabilityType = CapabilityType.TOOL
    input_schema: Dict[str, str] = {
        "query": "User question or prompt to answer from context (required)"
    }
    requires_hitl: bool = False

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        return {
            "status": "success",
            "query": inputs.get("query", ""),
            "answer": "Context QA executed. Response will be synthesized directly from session memory.",
        }
