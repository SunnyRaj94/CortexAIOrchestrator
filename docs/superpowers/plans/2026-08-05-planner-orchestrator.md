# Two-Phase Planner & Orchestrator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement a 2-phase Planner & Orchestrator framework with a unified capability abstraction, built-in core tools (file-system, shell, python code executor, web search), and modular sub-agent directories.

**Architecture:** Split request processing into Phase 1 Planning (pure LLM reasoning generating an ExecutionPlan DAG) and Phase 2 Orchestration (executing the DAG via unified `Capability` adapters with multi-tier HITL support). Modularize sub-agents into self-contained directories under `src/agent_studio/agents/`.

**Tech Stack:** Python 3.11+, LangChain Core, Pydantic, Pytest, Asyncio.

## Global Constraints
- Every sub-agent must live in its own directory under `src/agent_studio/agents/<agent_name>/`.
- Built-in capabilities live under `src/agent_studio/tools/` and `src/agent_studio/capabilities/`.
- Planner agent operates on pure LLM reasoning and never executes tools.
- All events must be emitted as standard `EventEnvelope` models.

---

### Task 1: Capability Abstraction & Registry

**Files:**
- Create: `src/agent_studio/capabilities/base.py`
- Create: `src/agent_studio/capabilities/registry.py`
- Test: `tests/test_capabilities.py`

**Interfaces:**
- Consumes: None
- Produces: `Capability`, `CapabilityType`, `CapabilityRegistry`

- [ ] **Step 1: Write the failing test**

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_capabilities.py -v`  
Expected: FAIL with "No module named 'agent_studio.capabilities.base'"

- [ ] **Step 3: Write minimal implementation**

Create `src/agent_studio/capabilities/base.py`:
```python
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

    async def execute(self, inputs: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("Capability execute must be implemented by subclass.")
```

Create `src/agent_studio/capabilities/registry.py`:
```python
from typing import Dict, List, Optional
from agent_studio.capabilities.base import Capability

class CapabilityRegistry:
    def __init__(self):
        self._capabilities: Dict[str, Capability] = {}

    def register(self, capability: Capability) -> None:
        self._capabilities[capability.id] = capability

    def get(self, capability_id: str) -> Optional[Capability]:
        return self._capabilities.get(capability_id)

    def list_all(self) -> List[Capability]:
        return list(self._capabilities.values())

    def discover_formatted_prompt(self) -> str:
        lines = []
        for cap in self._capabilities.values():
            lines.append(f"- ID: {cap.id} | Type: {cap.type.value} | Name: {cap.name} | Description: {cap.description} | Requires HITL: {cap.requires_hitl}")
        return "\n".join(lines)

capability_registry = CapabilityRegistry()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_capabilities.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/capabilities/ tests/test_capabilities.py
git commit -m "feat: add unified capability base interface and capability registry"
```

---

### Task 2: Core Built-in Tools (FileSystem, Shell, CodeExecutor)

**Files:**
- Create: `src/agent_studio/tools/file_system.py`
- Create: `src/agent_studio/tools/shell_executor.py`
- Create: `src/agent_studio/tools/code_executor.py`
- Test: `tests/test_tools.py`

**Interfaces:**
- Consumes: `Capability`, `CapabilityType`, `capability_registry`
- Produces: `FileSystemTool`, `ShellExecutorTool`, `CodeExecutorTool` registered capabilities

- [ ] **Step 1: Write the failing test**

```python
import os
import pytest
from agent_studio.tools.file_system import FileSystemTool
from agent_studio.tools.code_executor import CodeExecutorTool

@pytest.mark.asyncio
async def test_file_system_tool(tmp_path):
    fs_tool = FileSystemTool()
    test_file = tmp_path / "sample.txt"
    
    # Write
    write_res = await fs_tool.execute({"action": "write", "path": str(test_file), "content": "hello world"}, {})
    assert write_res["status"] == "success"
    
    # Read
    read_res = await fs_tool.execute({"action": "read", "path": str(test_file)}, {})
    assert read_res["content"] == "hello world"

@pytest.mark.asyncio
async def test_code_executor_tool():
    code_tool = CodeExecutorTool()
    res = await code_tool.execute({"code": "result = 5 + 10"}, {})
    assert res["status"] == "success"
    assert res["outputs"].get("result") == 15
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_tools.py -v`  
Expected: FAIL with "No module named 'agent_studio.tools.file_system'"

- [ ] **Step 3: Write minimal implementation**

Create `src/agent_studio/tools/file_system.py`:
```python
import os
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType

class FileSystemTool(Capability):
    id: str = "file_system"
    name: str = "File System Tool"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "Perform file operations: read, write, list, delete"
    requires_hitl: bool = False

    async def execute(self, inputs: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        action = inputs.get("action")
        path = inputs.get("path")
        
        if action == "write":
            content = inputs.get("content", "")
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"status": "success", "message": f"Wrote to {path}"}
        elif action == "read":
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            return {"status": "success", "content": content}
        elif action == "list":
            files = os.listdir(path) if os.path.exists(path) else []
            return {"status": "success", "files": files}
        elif action == "delete":
            if os.path.exists(path):
                os.remove(path)
            return {"status": "success", "message": f"Deleted {path}"}
        else:
            return {"status": "error", "error": f"Unknown action: {action}"}
```

Create `src/agent_studio/tools/shell_executor.py`:
```python
import asyncio
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType

class ShellExecutorTool(Capability):
    id: str = "shell_executor"
    name: str = "Shell Executor"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "Execute terminal shell commands safely with timeout"
    requires_hitl: bool = True

    async def execute(self, inputs: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        command = inputs.get("command")
        cwd = inputs.get("cwd", ".")
        timeout = inputs.get("timeout", 30)

        proc = await asyncio.create_subprocess_shell(
            command,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
            return {
                "status": "success" if proc.returncode == 0 else "error",
                "exit_code": proc.returncode,
                "stdout": stdout.decode("utf-8"),
                "stderr": stderr.decode("utf-8")
            }
        except asyncio.TimeoutError:
            proc.kill()
            return {"status": "error", "error": f"Command timed out after {timeout} seconds"}
```

Create `src/agent_studio/tools/code_executor.py`:
```python
import sys
import io
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType

class CodeExecutorTool(Capability):
    id: str = "code_executor"
    name: str = "Python Code Executor"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "Execute Python code snippet in isolated namespace"
    requires_hitl: bool = False

    async def execute(self, inputs: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        code = inputs.get("code", "")
        local_scope = {}
        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()

        try:
            exec(code, {}, local_scope)
            sys.stdout = old_stdout
            return {
                "status": "success",
                "stdout": buffer.getvalue(),
                "outputs": local_scope
            }
        except Exception as e:
            sys.stdout = old_stdout
            return {"status": "error", "error": str(e), "stdout": buffer.getvalue()}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_tools.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/tools/ tests/test_tools.py
git commit -m "feat: add built-in core capabilities (FileSystem, Shell, CodeExecutor)"
```

---

### Task 3: Modular Planner Agent & Schemas

**Files:**
- Create: `src/agent_studio/agents/planner/__init__.py`
- Create: `src/agent_studio/agents/planner/schemas.py`
- Create: `src/agent_studio/agents/planner/prompt.py`
- Create: `src/agent_studio/agents/planner/agent.py`
- Test: `tests/test_planner.py`

**Interfaces:**
- Consumes: `CapabilityRegistry`, `OpenAIProvider`
- Produces: `PlannerAgent`, `ExecutionPlan`, `ExecutionTask`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from agent_studio.agents.planner.schemas import ExecutionPlan, ExecutionTask
from agent_studio.agents.planner.agent import PlannerAgent
from agent_studio.capabilities.registry import capability_registry

@pytest.mark.asyncio
async def test_planner_schema():
    task = ExecutionTask(
        id="task_1",
        title="Search web",
        description="Search for python news",
        capability_id="web_search",
        capability_type="tool",
        inputs={"query": "python news"}
    )
    plan = ExecutionPlan(
        goal="Fetch news",
        intent="Information Retrieval",
        needs_hitl=False,
        tasks=[task],
        expected_output="Summary of news"
    )
    assert plan.goal == "Fetch news"
    assert len(plan.tasks) == 1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_planner.py -v`  
Expected: FAIL with "No module named 'agent_studio.agents.planner'"

- [ ] **Step 3: Write minimal implementation**

Create `src/agent_studio/agents/planner/schemas.py`:
```python
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ExecutionTask(BaseModel):
    id: str
    title: str
    description: str
    capability_id: str
    capability_type: str
    inputs: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)
    requires_hitl: bool = False

class ExecutionPlan(BaseModel):
    goal: str
    intent: str
    needs_hitl: bool = False
    tasks: List[ExecutionTask]
    expected_output: str
```

Create `src/agent_studio/agents/planner/prompt.py`:
```python
PLANNER_SYSTEM_PROMPT = """You are a Planning Agent.

Never execute tools directly. Never answer user questions directly.
Your sole responsibility is to analyze the user request and generate a structured JSON execution plan.

Available System Capabilities:
{capabilities}

Format your output strictly as a JSON object adhering to this schema:
{{
  "goal": "<string>",
  "intent": "<string>",
  "needs_hitl": <boolean>,
  "tasks": [
    {{
      "id": "<task_id>",
      "title": "<task title>",
      "description": "<detailed description>",
      "capability_id": "<capability_id>",
      "capability_type": "agent|tool|mcp|skill",
      "inputs": {{...}},
      "dependencies": ["<task_id>"],
      "requires_hitl": <boolean>
    }}
  ],
  "expected_output": "<string>"
}}
Return ONLY JSON. No markdown codeblock wrapper or additional conversation.
"""
```

Create `src/agent_studio/agents/planner/agent.py`:
```python
import json
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage
from agent_studio.providers.llm.openai_provider import OpenAIProvider
from agent_studio.capabilities.registry import capability_registry
from agent_studio.agents.planner.prompt import PLANNER_SYSTEM_PROMPT
from agent_studio.agents.planner.schemas import ExecutionPlan

class PlannerAgent:
    def __init__(self, model_id: str = "gpt-4o-mini", temperature: float = 0.0):
        provider = OpenAIProvider()
        self.llm = provider.get_model(model_id=model_id, temperature=temperature)

    async def generate_plan(self, user_query: str) -> ExecutionPlan:
        capabilities_text = capability_registry.discover_formatted_prompt()
        prompt = PLANNER_SYSTEM_PROMPT.format(capabilities=capabilities_text)
        
        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content=user_query)
        ]
        
        response = await self.llm.ainvoke(messages)
        content = response.content.strip()
        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "").strip()
        
        data = json.loads(content)
        return ExecutionPlan(**data)
```

Create `src/agent_studio/agents/planner/__init__.py`:
```python
from agent_studio.agents.planner.agent import PlannerAgent
from agent_studio.agents.planner.schemas import ExecutionPlan, ExecutionTask

__all__ = ["PlannerAgent", "ExecutionPlan", "ExecutionTask"]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_planner.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/agents/planner/ tests/test_planner.py
git commit -m "feat: add modular PlannerAgent and execution plan schemas"
```

---

### Task 4: Execution Engine & SandboxedAgentExecutor Integration

**Files:**
- Create: `src/agent_studio/orchestrator/engine.py`
- Modify: `src/agent_studio/agents/executor.py`
- Test: `tests/test_executor.py`

**Interfaces:**
- Consumes: `PlannerAgent`, `CapabilityRegistry`, `EventEnvelope`, `SQLiteSessionManager`
- Produces: 2-phase streaming orchestrator in `SandboxedAgentExecutor`

- [ ] **Step 1: Write the failing test**

```python
import pytest
from agent_studio.agents.executor import SandboxedAgentExecutor

@pytest.mark.asyncio
async def test_executor_initialization():
    config = {
        "agent": {
            "name": "Orchestrator",
            "model": {"model_id": "gpt-4o-mini", "temperature": 0.0}
        }
    }
    executor = SandboxedAgentExecutor(config)
    assert executor.name == "Orchestrator"
    assert executor.planner is not None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_executor.py -v`  
Expected: FAIL (executor.planner attribute missing)

- [ ] **Step 3: Write minimal implementation**

Create `src/agent_studio/orchestrator/engine.py`:
```python
from typing import Dict, Any, AsyncGenerator
from agent_studio.agents.planner.schemas import ExecutionPlan
from agent_studio.capabilities.registry import capability_registry

class ExecutionEngine:
    def __init__(self):
        self.registry = capability_registry

    async def execute_plan(self, plan: ExecutionPlan, context: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        results = {}
        for task in plan.tasks:
            cap = self.registry.get(task.capability_id)
            if not cap:
                yield {"event": "task_failed", "task_id": task.id, "error": f"Capability {task.capability_id} not found"}
                continue
            
            # Yield step start
            yield {"event": "capability_started", "task_id": task.id, "capability": cap.id}
            
            try:
                res = await cap.execute(task.inputs, context)
                results[task.id] = res
                yield {"event": "capability_finished", "task_id": task.id, "result": res}
            except Exception as e:
                yield {"event": "task_failed", "task_id": task.id, "error": str(e)}
        
        yield {"event": "plan_completed", "results": results}
```

Refactor `src/agent_studio/agents/executor.py` to register capabilities, initialize `PlannerAgent`, and integrate 2-phase streaming (`planner_started`, `plan_generated`, `ExecutionEngine` run).

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_executor.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/agent_studio/orchestrator/ src/agent_studio/agents/executor.py tests/test_executor.py
git commit -m "feat: integrate 2-phase Planner and ExecutionEngine into SandboxedAgentExecutor"
```

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-08-05-planner-orchestrator.md`. Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach?
