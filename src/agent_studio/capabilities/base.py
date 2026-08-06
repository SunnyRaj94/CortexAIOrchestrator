from enum import Enum
from typing import Any, Dict, List
from pydantic import BaseModel, Field


class CapabilityType(str, Enum):
    AGENT = "agent"
    TOOL = "tool"
    MCP = "mcp"
    SKILL = "skill"


class Capability(BaseModel):
    id: str
    name: str
    type: CapabilityType
    description: str
    input_schema: Dict[str, Any] = Field(default_factory=dict)
    output_schema: Dict[str, Any] = Field(default_factory=dict)
    requires_hitl: bool = False
    tags: List[str] = Field(default_factory=list)

    def to_openai_tool(self) -> Dict[str, Any]:
        properties = {}
        if isinstance(self.input_schema, dict):
            for k, v in self.input_schema.items():
                properties[k] = {"type": "string", "description": str(v)}
        return {
            "type": "function",
            "function": {
                "name": self.id,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                },
            },
        }

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        raise NotImplementedError("Capability execute must be implemented by subclass.")

