# Modular ResearchAgent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Create a modular `ResearchAgent` supporting simple vs deep research modes and file system persistence.

**Architecture:** Create `src/agent_studio/agents/research/` containing `agent.py`, `prompt.py`, and `schemas.py`, and wire `SubAgentCapability` in `agents/__init__.py` to delegate execution.

**Tech Stack:** Python 3.11+, LangChain Core, Pydantic, Pytest.

## Global Constraints
- `ResearchAgent` must live in `src/agent_studio/agents/research/`.
- Must support simple (1-2 queries) and deep (multi-query) research.

---

### Task 1: Create Modular ResearchAgent & Wire SubAgentCapability

**Files:**
- Create: `src/agent_studio/agents/research/__init__.py`
- Create: `src/agent_studio/agents/research/schemas.py`
- Create: `src/agent_studio/agents/research/prompt.py`
- Create: `src/agent_studio/agents/research/agent.py`
- Modify: `src/agent_studio/agents/__init__.py`
- Test: `tests/test_research_agent.py`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from agent_studio.agents.research import ResearchAgent

@pytest.mark.asyncio
async def test_research_agent_simple_execution():
    agent = ResearchAgent()
    res = await agent.execute_research(query="Python 3.12 release date", depth="simple")
    assert res["status"] == "success"
    assert "summary" in res
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_research_agent.py -v`  
Expected: FAIL with ImportError (cannot import `ResearchAgent` from `agent_studio.agents.research`)

- [ ] **Step 3: Write minimal implementation**

1. Create `src/agent_studio/agents/research/schemas.py`.
2. Create `src/agent_studio/agents/research/prompt.py`.
3. Create `src/agent_studio/agents/research/agent.py`.
4. Create `src/agent_studio/agents/research/__init__.py`.
5. Update `SubAgentCapability.execute` in `src/agent_studio/agents/__init__.py` to delegate execution.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_research_agent.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/agents/research/ src/agent_studio/agents/__init__.py tests/test_research_agent.py
git commit -m "feat: add modular ResearchAgent with simple/deep research modes and file persistence"
```
