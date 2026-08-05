# Architecture Spec: ExecutionEngine Human-In-The-Loop (HITL) Pause & Resume Integration

**Date**: 2026-08-05  
**Status**: Proposed  

---

## Executive Summary

Currently, `ExecutionEngine` iterates over plan tasks and executes capabilities immediately without checking `plan.needs_hitl`, `task.requires_hitl`, or `cap.requires_hitl`.

This spec integrates `hitl_manager` directly into `ExecutionEngine` to enforce Human-In-The-Loop authorization gates.

---

## Component Specification

### 1. Plan-Level HITL (`SandboxedAgentExecutor`)
If `plan.needs_hitl` is `True`, `SandboxedAgentExecutor` emits `hitl_request` with the full `ExecutionPlan` payload and awaits plan authorization before invoking `engine.execute_plan()`.

### 2. Step-Level HITL (`ExecutionEngine`)
In `ExecutionEngine.execute_plan`:
Before executing `cap.execute()`:
```python
if task.requires_hitl or cap.requires_hitl:
    request_id = f"req_{uuid.uuid4().hex[:8]}"
    event = hitl_manager.create_request(request_id, cap.id, task.inputs)
    
    # 1. Yield SSE event for UI to render approval modal
    yield {
        "event": "hitl_request",
        "request_id": request_id,
        "task_id": task.id,
        "capability": cap.id,
        "inputs": task.inputs,
        "prompt": f"Authorize execution of {cap.name} with inputs: {task.inputs}"
    }

    # 2. Pause execution until user resolves request via API
    await event.wait()

    # 3. Retrieve decision
    req = hitl_manager.pop_request(request_id)
    if not req or not req.get("approved"):
        yield {"event": "task_skipped", "task_id": task.id, "reason": "Execution rejected by user."}
        continue
```

---

## User Review Gate

Please review this design spec for integrating HITL approval into `ExecutionEngine`. Let me know if you approve so we can proceed to implementation!
