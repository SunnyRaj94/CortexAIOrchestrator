# ExecutionEngine HITL Integration & Markdown Response Synthesis Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement HITL approval pause/resume in `ExecutionEngine` and synthesize clean Markdown responses for the user.

**Architecture:** Update `ExecutionEngine.execute_plan` in `orchestrator/engine.py` to check `requires_hitl` and wait on `hitl_manager`, and update `executor.py` to synthesize final Markdown using `self.llm`.

**Tech Stack:** Python 3.11+, Asyncio, LangChain Core, Pytest.

## Global Constraints
- `ExecutionEngine` must pause on `requires_hitl`.
- Final response must be formatted Markdown.

---

### Task 1: Implement HITL Pause/Resume in ExecutionEngine & Markdown Synthesis in Executor

**Files:**
- Modify: `src/agent_studio/orchestrator/engine.py`
- Modify: `src/agent_studio/agents/executor.py`
- Test: `tests/test_hitl_and_synthesis.py`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from agent_studio.orchestrator.engine import ExecutionEngine
from agent_studio.agents.planner.schemas import ExecutionPlan, ExecutionTask
from agent_studio.capabilities.registry import capability_registry
from agent_studio.tools.file_system import FileSystemTool

@pytest.mark.asyncio
async def test_hitl_pause_and_resume():
    fs = FileSystemTool(requires_hitl=True)
    capability_registry.register(fs)
    
    plan = ExecutionPlan(
        goal="Test write",
        intent="Testing",
        needs_hitl=True,
        tasks=[
            ExecutionTask(
                id="task_1",
                title="Write file",
                description="Write test file",
                capability_id="file_system",
                capability_type="tool",
                inputs={"action": "write", "path": "/tmp/test.txt", "content": "hi"},
                requires_hitl=True
            )
        ],
        expected_output="Done"
    )
    
    engine = ExecutionEngine()
    gen = engine.execute_plan(plan, context={})
    
    # First event should be hitl_request
    event1 = await gen.anext()
    assert event1["event"] == "hitl_request"
    assert "request_id" in event1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_hitl_and_synthesis.py -v`  
Expected: FAIL (event1 is capability_started instead of hitl_request)

- [ ] **Step 3: Write minimal implementation**

1. Update `ExecutionEngine.execute_plan` in `src/agent_studio/orchestrator/engine.py` to check `requires_hitl` and wait on `hitl_manager`.
2. Update `SandboxedAgentExecutor.run_stream` in `src/agent_studio/agents/executor.py` to synthesize final Markdown.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_hitl_and_synthesis.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/orchestrator/engine.py src/agent_studio/agents/executor.py tests/test_hitl_and_synthesis.py
git commit -m "feat: implement HITL pause/resume in ExecutionEngine and Markdown response synthesis in executor"
```
