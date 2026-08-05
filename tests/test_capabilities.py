import pytest
from agent_studio.capabilities.base import Capability, CapabilityType
from agent_studio.capabilities.registry import CapabilityRegistry


class DummyCapability(Capability):
    id: str = "dummy_tool"
    name: str = "Dummy Tool"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "A dummy capability for testing"
    requires_hitl: bool = False

    async def execute(self, inputs: dict, context: dict) -> dict:
        return {"result": f"processed {inputs.get('text', '')}"}


@pytest.mark.asyncio
async def test_capability_registry():
    registry = CapabilityRegistry()
    dummy = DummyCapability()
    registry.register(dummy)

    fetched = registry.get("dummy_tool")
    assert fetched is not None
    assert fetched.name == "Dummy Tool"

    res = await fetched.execute({"text": "hello"}, {})
    assert res == {"result": "processed hello"}
