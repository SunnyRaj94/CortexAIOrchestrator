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
            
            yield {"event": "capability_started", "task_id": task.id, "capability": cap.id}
            
            try:
                res = await cap.execute(task.inputs, context)
                results[task.id] = res
                yield {"event": "capability_finished", "task_id": task.id, "result": res}
            except Exception as e:
                yield {"event": "task_failed", "task_id": task.id, "error": str(e)}
        
        yield {"event": "plan_completed", "results": results}
