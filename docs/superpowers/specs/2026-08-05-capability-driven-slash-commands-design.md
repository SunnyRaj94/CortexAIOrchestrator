# Architecture Spec: Capability Registry Driven Entity Registry & Sub-Agent Auto-Registration

**Date**: 2026-08-05  
**Status**: Proposed  

---

## Executive Summary

Currently, slash commands (`/agents` and `/tools`) query `DynamicEntityRegistry`, which uses hardcoded tool imports (`CustomWebSearchTool`) and YAML file scanning.

This spec unifies all entity discovery under **`capability_registry`**:
1. **Sub-Agent Auto-Registration**: Implement `register_all_agents()` in `src/agent_studio/agents/__init__.py` to register all specialized sub-agents (`ResearchAgent`, `PlannerAgent`, etc.) as `CapabilityType.AGENT`.
2. **Unified Slash Commands**: Update `DynamicEntityRegistry` (`src/agent_studio/core/entity_registry.py`) to query `capability_registry` for `/agents` and `/tools`.

---

## Component Specification

### 1. `register_all_agents()` (`src/agent_studio/agents/__init__.py`)

```python
from agent_studio.capabilities.registry import capability_registry
from agent_studio.capabilities.base import Capability, CapabilityType

class SubAgentCapability(Capability):
    type: CapabilityType = CapabilityType.AGENT

def register_all_agents() -> None:
    """Auto-register specialized sub-agents into capability_registry."""
    # Registers ResearchAgent, PlannerAgent, etc.
    ...
```

### 2. `DynamicEntityRegistry` (`src/agent_studio/core/entity_registry.py`)

```python
from agent_studio.capabilities.registry import capability_registry
from agent_studio.capabilities.base import CapabilityType

class DynamicEntityRegistry:
    def get_agents((self) -> List[Dict[str, Any]]:
        caps = capability_registry.list_all()
        return [
            {
                "name": c.id,
                "description": c.description,
                "type": "agent",
                "usage": f"/agent {c.id} <message>",
            }
            for c in caps if c.type == CapabilityType.AGENT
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
            for c in caps if c.type == CapabilityType.TOOL
        ]
```

---

## User Review Gate

Please review this design spec for unifying `/agents` and `/tools` slash commands with `capability_registry`. Let me know if you approve so we can proceed to the implementation plan!
