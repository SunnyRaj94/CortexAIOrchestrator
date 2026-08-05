# WebSearch Capability Conversion & Built-in Auto-Registration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Convert `WebSearchTool` to a standard `Capability` and implement `register_all_builtins()` in `src/agent_studio/tools/__init__.py`.

**Architecture:** Refactor `web_search.py` to subclass `Capability`, add `register_all_builtins()` in `tools/__init__.py`, and update `executor.py` to use auto-registration.

**Tech Stack:** Python 3.11+, Pydantic, Pytest.

## Global Constraints
- All tools must inherit from `Capability`.
- `register_all_builtins()` must register all core tool capabilities.

---

### Task 1: Refactor WebSearchTool to Capability and Add Auto-Registration

**Files:**
- Modify: `src/agent_studio/tools/web_search.py`
- Create: `src/agent_studio/tools/__init__.py`
- Modify: `src/agent_studio/agents/executor.py`
- Test: `tests/test_tools_autoregistration.py`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from agent_studio.capabilities.registry import capability_registry
from agent_studio.tools import register_all_builtins, WebSearchTool

def test_auto_registration():
    register_all_builtins()
    assert capability_registry.get("file_system") is not None
    assert capability_registry.get("shell_executor") is not None
    assert capability_registry.get("code_executor") is not None
    assert capability_registry.get("web_search") is not None

@pytest.mark.asyncio
async def test_web_search_capability():
    tool = WebSearchTool()
    assert tool.id == "web_search"
    assert tool.requires_hitl is True
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_tools_autoregistration.py -v`  
Expected: FAIL with ImportError (cannot import `register_all_builtins` from `agent_studio.tools`)

- [ ] **Step 3: Write minimal implementation**

1. Update `src/agent_studio/tools/web_search.py` to inherit from `Capability`.
2. Create `src/agent_studio/tools/__init__.py` with `register_all_builtins()`.
3. Simplify `SandboxedAgentExecutor.__init__` in `src/agent_studio/agents/executor.py`.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_tools_autoregistration.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/tools/ src/agent_studio/agents/executor.py tests/test_tools_autoregistration.py
git commit -m "feat: convert WebSearchTool to Capability and add built-in auto-registration"
```
