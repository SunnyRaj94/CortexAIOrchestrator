# Set GlobalPlannerAgent as Default API Endpoint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Make `GlobalPlannerAgent` the system-wide default agent configuration for all backend chat streaming API endpoints.

**Architecture:** Add `global_planner_agent.yaml` to `configs/local/agents/` and update default parameter bindings in `src/agent_studio/api/v1/chat.py`.

**Tech Stack:** Python 3.11+, FastAPI, Pytest.

## Global Constraints
- Do not modify existing API route signatures or return schemas.
- Ensure all API tests pass.

---

### Task 1: Add GlobalPlannerAgent YAML Config & Update API Defaults

**Files:**
- Create: `configs/local/agents/global_planner_agent.yaml`
- Modify: `src/agent_studio/api/v1/chat.py:16-114`
- Test: `tests/test_api_default_agent.py`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from fastapi.testclient import TestClient
from agent_studio.main import app

client = TestClient(app)

def test_default_agent_is_global_planner():
    # Verify that requesting stream defaults to GlobalPlannerAgent without erroring on missing config
    response = client.get("/api/v1/conversations/conv_test_default/stream")
    assert response.status_code == 200
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_api_default_agent.py -v`  
Expected: FAIL (404 missing agent config or old default ResearchAgent)

- [ ] **Step 3: Write minimal implementation**

1. Create `configs/local/agents/global_planner_agent.yaml`:
```yaml
agent:
  name: "GlobalPlannerAgent"
  description: "Global Orchestrator Agent using 2-Phase Planning & Capability Orchestration."
  model:
    provider: "openai"
    model_id: "gpt-4o-mini"
    temperature: 0.0
  sandbox:
    max_execution_time_seconds: 300
    max_tool_iterations: 20
    allow_file_write: true
  tools:
    builtins:
      - "file_system"
      - "shell_executor"
      - "code_executor"
      - "search_web"
  system_prompt: |
    You are GlobalPlannerAgent, the main orchestrator agent.
```

2. Update `src/agent_studio/api/v1/chat.py` defaults to `"GlobalPlannerAgent"`.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_api_default_agent.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add configs/local/agents/global_planner_agent.yaml src/agent_studio/api/v1/chat.py tests/test_api_default_agent.py
git commit -m "feat: set GlobalPlannerAgent as default system agent across API endpoints"
```
