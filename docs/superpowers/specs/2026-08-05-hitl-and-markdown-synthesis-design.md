# Architecture Spec: ExecutionEngine HITL Integration & Markdown Response Synthesis

**Date**: 2026-08-05  
**Status**: Proposed  

---

## Executive Summary

1. **HITL Pause & Resume**: Currently, capability execution runs without pausing for user authorization even when `requires_hitl` is `True`. We integrate `hitl_manager` into `ExecutionEngine` and `SandboxedAgentExecutor` to emit `hitl_request` and await user approval before proceeding.
2. **Markdown Response Synthesis**: Currently, final output dumps raw stringified JSON dictionaries to the UI. We introduce a synthesis step using `self.llm` to transform task execution outputs into clean, user-friendly GitHub Flavored Markdown.

---

## Component Specification

### 1. ExecutionEngine HITL Integration (`src/agent_studio/orchestrator/engine.py`)

Before calling `cap.execute()`:
```python
if task.requires_hitl or cap.requires_hitl:
    request_id = f"req_{uuid.uuid4().hex[:8]}"
    event = hitl_manager.create_request(request_id, cap.id, task.inputs)

    # Emit HITL SSE event to client
    yield {
        "event": "hitl_request",
        "request_id": request_id,
        "task_id": task.id,
        "capability": cap.id,
        "inputs": task.inputs,
        "prompt": f"Authorize execution of {cap.name} with parameters: {task.inputs}",
    }

    # Pause until client approves/rejects
    await event.wait()

    req = hitl_manager.pop_request(request_id)
    if not req or not req.get("approved"):
        yield {
            "event": "task_skipped",
            "task_id": task.id,
            "reason": "Execution rejected by user.",
        }
        continue
```

### 2. Markdown Response Synthesizer (`src/agent_studio/agents/executor.py`)

After `engine.execute_plan()` finishes:
```python
synth_prompt = f"""User Query: {user_input}
Execution Goal: {plan.goal}
Task Outputs: {json.dumps(final_outputs, indent=2)}

Provide a clear, direct, and beautifully formatted Markdown response answering the user's request based on the task outputs above. Do NOT include raw JSON dictionaries unless explicitly requested by the user. Use markdown bullet points, bolding, and headers.
"""

synth_resp = await self.llm.ainvoke([
    SystemMessage(content="You format task outputs into clean Markdown answers."),
    HumanMessage(content=synth_prompt)
])

final_markdown = str(synth_resp.content)
```

---

## User Review Gate

Please review this design spec for HITL pause/resume and Markdown response synthesis. Let me know if you approve so we can proceed to implementation!
