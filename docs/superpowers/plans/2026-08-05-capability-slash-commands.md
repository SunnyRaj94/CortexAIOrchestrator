# Capability-Driven Entity Registry & Slash Commands Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Register sub-agents into `capability_registry` as `CapabilityType.AGENT` and connect `/agents` and `/tools` slash commands directly to `capability_registry`.

**Architecture:** Implement `register_all_agents()` in `agents/__init__.py` and refactor `DynamicEntityRegistry` in `core/entity_registry.py` to query `capability_registry`.

**Tech Stack:** Python 3.11+, Pydantic, Pytest.

## Global Constraints
- `DynamicEntityRegistry` must query `capability_registry`.

---

### Task 1: Implement Sub-Agent Auto-Registration & Refactor DynamicEntityRegistry

**Files:**
- Modify: `src/agent_studio/agents/__init__.py`
- Modify: `src/agent_studio/core/entity_registry.py`
- Modify: `src/agent_studio/agents/executor.py`
- Test: `tests/test_capability_slash_commands.py`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from agent_studio.core.entity_registry import DynamicEntityRegistry
from agent_studio.tools import register_all_builtins
from agent_studio.agents import register_all_agents

def test_entity_registry_uses_capabilities():
    register_all_builtins()
    register_all_agents()
    
    registry = DynamicEntityRegistry()
    agents = registry.get_agents()
    tools = registry.get_tools()
    
    agent_names = [a["name"] for a in agents]
    tool_names = [t["name"] for t in tools]
    
    assert "research_agent" in agent_names or "planner_agent" in agent_names
    assert "file_system" in tool_names
    assert "shell_executor" in tool_names
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_capability_slash_commands.py -v`  
Expected: FAIL with ImportError (cannot import `register_all_agents` from `agent_studio.agents`)

- [ ] **Step 3: Write minimal implementation**

1. Add `SubAgentCapability` and `register_all_agents()` in `src/agent_studio/agents/__init__.py`.
2. Refactor `DynamicEntityRegistry` in `src/agent_studio/core/entity_registry.py` to filter `capability_registry.list_all()`.
3. Call `register_all_agents()` in `SandboxedAgentExecutor.__init__`.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_capability_slash_commands.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/agents/__init__.py src/agent_studio/core/entity_registry.py src/agent_studio/agents/executor.py tests/test_capability_slash_commands.py
git commit -m "feat: connect sub-agents and slash commands directly to capability registry"
```
