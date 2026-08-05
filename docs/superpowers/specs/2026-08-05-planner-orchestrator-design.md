# Architecture Spec: Two-Phase Planner & Orchestrator with Unified Capability Abstraction

**Date**: 2026-08-05  
**Status**: Proposed  

---

## Executive Summary

The current architecture uses a monolithic `SandboxedAgentExecutor` where the agent operates as a single ReAct loop binding tools directly. As the system scales to accommodate multiple agents, MCP servers, and custom skills, this monolithic ReAct model becomes difficult to audit, optimize, and control.

This spec proposes splitting agent execution into **two distinct phases**:
1. **Phase 1: Planning (LLM Reasoning Only)**: A dedicated `PlannerAgent` analyzes user intent, discovers available system capabilities, decomposes goals into an execution DAG, and generates a structured `ExecutionPlan`. No tools or sub-agents are executed during this phase.
2. **Phase 2: Orchestration & Execution**: The main orchestrator (`SandboxedAgentExecutor`) executes the approved plan, handles Human-In-The-Loop (HITL) gates at both plan-level and step-level, streams real-time execution events, and invokes sub-agents, tools, MCP servers, or skills via a **Unified Capability Abstraction**.

Additionally, to support scalable sub-agent growth, every sub-agent will reside in its own dedicated directory under `src/agent_studio/agents/`. Furthermore, standard core tools (file-system management, shell/command execution, Python code execution, web search) will be built as modular `Capability` tools under `src/agent_studio/tools/`.

---

## System Architecture Diagram

```mermaid
flowchart TD
    User([User Request]) --> Exec[SandboxedAgentExecutor<br/>src/agent_studio/agents/executor.py]
    
    Exec --> Slash{Is Slash Command?}
    Slash -- Yes --> CmdExec[Execute Command directly]
    Slash -- No --> Phase1[Phase 1: Planning]

    subgraph Phase 1: Pure Reasoning
        Phase1 --> PlannerAgent[PlannerAgent<br/>src/agent_studio/agents/planner/agent.py]
        PlannerAgent --> RegQuery[Query CapabilityRegistry]
        RegQuery --> CapReg[CapabilityRegistry]
        PlannerAgent --> PlanGen[Generate ExecutionPlan DAG]
    end

    PlanGen --> HITLPlanCheck{Plan Needs HITL?}
    HITLPlanCheck -- Yes --> PlanHITL[Wait for User Plan Approval]
    PlanHITL -- Approved --> Phase2[Phase 2: Execution Engine]
    PlanHITL -- Rejected --> Stop([Stop Execution])

    HITLPlanCheck -- No --> Phase2

    subgraph Phase 2: Orchestrated DAG Execution
        Phase2 --> Engine[ExecutionEngine<br/>src/agent_studio/orchestrator/engine.py]
        Engine --> TaskLoop[Iterate DAG Tasks]

        TaskLoop --> StepHITLCheck{Capability/Task<br/>Requires HITL?}
        StepHITLCheck -- Yes --> StepHITL[Wait for Step Authorization]
        StepHITL -- Approved --> ExecCap[Execute Capability]
        StepHITL -- Rejected --> TaskFail[Handle Step Rejection/Skip]

        StepHITLCheck -- No --> ExecCap

        ExecCap --> CapEnum[Unified Capability]
        CapEnum --> SubAgents[Modular Sub-Agents<br/>e.g. agents/research/agent.py]
        CapEnum --> CoreTools[Built-in Tools<br/>FileSystem, Shell, PythonREPL, WebSearch]
        CapEnum --> MCPServers[MCP Servers]
        CapEnum --> CustomSkills[Skills]

        ExecCap --> Stream[Stream SSE Event Envelopes]
    end

    Stream --> FinalResponse([Final Response Streamed to User])
```

---

## Directory & Modular Agent Structure

To support exponential growth of specialized sub-agents and built-in system capabilities, components are modularized under `src/agent_studio/`:

```text
src/agent_studio/
├── capabilities/                # Unified Capability Abstraction Layer
│   ├── __init__.py
│   ├── base.py                  # Base Capability class & schemas
│   ├── registry.py              # Central CapabilityRegistry singleton
│   ├── agents/                  # Adapters wrapping sub-agents as Capabilities
│   ├── tools/                   # Adapters wrapping Python tools as Capabilities
│   ├── mcp/                     # Adapters wrapping MCP tools/servers
│   └── skills/                  # Adapters wrapping custom skills
├── tools/                       # Core Built-in Tools
│   ├── __init__.py
│   ├── web_search.py            # Web search capability
│   ├── file_system.py           # File read/write/list/delete capability (Antigravity-like)
│   ├── shell_executor.py        # Command execution tool with sandboxing & safety checks
│   └── code_executor.py         # Python code execution / REPL tool
├── agents/                      # Specialized Agent Modules & Main Entry
│   ├── __init__.py
│   ├── executor.py              # Main Orchestrator / SandboxedAgentExecutor
│   ├── planner/                 # Phase 1: Planning Agent
│   │   ├── __init__.py
│   │   ├── agent.py             # Non-executing LLM Planner logic
│   │   ├── prompt.py            # Planner system prompt & capability injection
│   │   └── schemas.py           # Pydantic schemas for ExecutionPlan, Task, etc.
│   ├── research/                # Sub-Agent: Research Agent
│   │   ├── __init__.py
│   │   ├── agent.py             # Research agent definition
│   │   ├── prompt.py            # Research agent system prompt
│   │   └── tools.py             # Research-specific tools/helpers
│   └── [future_agent]/          # Generic sub-agent folder convention
│       ├── __init__.py
│       ├── agent.py
│       └── prompt.py
└── orchestrator/                # Execution Engine Core
    ├── __init__.py
    ├── engine.py                # DAG solver & async task runner
    ├── hitl_manager.py          # HITL state manager & queue handler
    └── events.py                # Standard SSE Event Envelope emitter
```

---

## Core Component Specification

### 1. Unified Capability Abstraction (`src/agent_studio/capabilities/base.py`)

Every agent, tool, MCP server, or skill implements the `Capability` interface:

```python
from enum import Enum
from typing import Any, Dict, Optional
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
    tags: list[str] = Field(default_factory=list)

    async def execute(self, inputs: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the capability action."""
        raise NotImplementedError
```

### 2. Core Built-in Tools (`src/agent_studio/tools/`)

The following tools will be provided out-of-the-box as capabilities:

1. **FileSystemTool (`file_system.py`)**: Antigravity-style file operations (`read_file`, `write_file`, `list_dir`, `delete_file`).
2. **ShellExecutorTool (`shell_executor.py`)**: Safe command-line execution tool with timeout enforcement and output capturing. Requires HITL by default (`requires_hitl=True`).
3. **CodeExecutorTool (`code_executor.py`)**: Isolated Python code execution engine / REPL for data processing, chart generation, or math computation.
4. **WebSearchTool (`web_search.py`)**: Existing web search tool registered as a capability.

---

### 3. Planner Schemas & Output (`src/agent_studio/agents/planner/schemas.py`)

```python
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ExecutionTask(BaseModel):
    id: str
    title: str
    description: str
    capability_id: str
    capability_type: str  # agent | tool | mcp | skill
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

### 4. Human-In-The-Loop (HITL) Workflow

The system supports multi-tier HITL approval:
1. **Plan-Level HITL**: If `plan.needs_hitl` is set to `True` by the Planner, the Orchestrator emits a `hitl_request` event with the full plan DAG and awaits user response (`approved`, `modify`, `reject`).
2. **Step-Level HITL**: During execution, if a target capability has `requires_hitl=True` (e.g. `ShellExecutorTool` or destructive file edits) or `task.requires_hitl` is set, the `ExecutionEngine` pauses before running that task, emits `hitl_request` to the user's session queue, and resumes only upon authorization.

---

## Event Lifecycle & Streaming Format

Execution lifecycle events adhere strictly to the existing `EventEnvelope` model:

- `planner_started`: Planner agent started prompt analysis.
- `planner_finished`: Planner agent generated the plan.
- `plan_generated`: Structured plan payload emitted to UI.
- `hitl_requested`: Emitted when plan-level or step-level approval is required.
- `plan_approved` / `plan_rejected`: Emitted upon user HITL response.
- `agent_started` / `agent_finished`: Sub-agent execution boundaries.
- `tool_started` / `tool_finished`: Tool/MCP/Skill execution boundaries.
- `final_response`: Complete execution output.

---

## Implementation Plan Overview

1. **Capability Layer**: Build `Capability` base class and `CapabilityRegistry`.
2. **Core Tools**: Implement `file_system.py`, `shell_executor.py`, `code_executor.py`, and register `web_search.py`.
3. **Modular Agents Folder**: Restructure `src/agent_studio/agents/` into modular sub-directories.
4. **Planner Agent**: Implement non-executing reasoning LLM in `agents/planner/`.
5. **Execution Engine & HITL Manager**: Implement DAG runner in `orchestrator/engine.py`.
6. **Orchestrator Integration**: Refactor `SandboxedAgentExecutor` in `agents/executor.py` to drive Phase 1 and Phase 2.
7. **Testing & Verification**: Validate end-to-end event streaming and HITL authorization loops.
