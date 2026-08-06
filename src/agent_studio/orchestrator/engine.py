import uuid
from typing import Dict, Any, AsyncGenerator
from agent_studio.agents.planner.schemas import ExecutionPlan
from agent_studio.capabilities.registry import capability_registry
from agent_studio.core.hitl import hitl_manager


class ExecutionEngine:
    def __init__(self):
        from agent_studio.tools import register_all_builtins
        from agent_studio.agents import register_all_agents

        register_all_builtins()
        register_all_agents()
        self.registry = capability_registry

    async def execute_plan(
        self, plan: ExecutionPlan, context: Dict[str, Any]
    ) -> AsyncGenerator[Dict[str, Any], None]:
        results = {}
        for task in plan.tasks:
            cap = self.registry.get(task.capability_id)
            if not cap:
                yield {
                    "event": "task_failed",
                    "task_id": task.id,
                    "error": f"Capability {task.capability_id} not found",
                }
                continue

            # HITL Gate Check
            if task.requires_hitl or cap.requires_hitl:
                request_id = f"req_{uuid.uuid4().hex[:8]}"
                event = hitl_manager.create_request(request_id, cap.id, task.inputs)

                yield {
                    "event": "hitl_request",
                    "request_id": request_id,
                    "task_id": task.id,
                    "capability": cap.id,
                    "inputs": task.inputs,
                    "prompt": f"Authorize execution of {cap.name} with inputs: {task.inputs}",
                }

                # Pause execution until user approves/rejects
                await event.wait()

                req = hitl_manager.pop_request(request_id)
                if not req or not req.get("approved"):
                    yield {
                        "event": "task_skipped",
                        "task_id": task.id,
                        "reason": "Execution rejected by user approval.",
                    }
                    continue
                context["user_confirmation"] = True

            yield {
                "event": "capability_started",
                "task_id": task.id,
                "capability": cap.id,
            }

            try:
                res = await cap.execute(task.inputs, context)
                results[task.id] = res
                yield {
                    "event": "capability_finished",
                    "task_id": task.id,
                    "result": res,
                }
            except Exception as e:
                yield {"event": "task_failed", "task_id": task.id, "error": str(e)}

        yield {"event": "plan_completed", "results": results}
