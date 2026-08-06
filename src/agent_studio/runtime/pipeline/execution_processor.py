import asyncio
import uuid
from typing import Optional
from agent_studio.runtime.pipeline.base import BaseProcessor
from agent_studio.runtime.domain.request import ExecutionRequest
from agent_studio.runtime.domain.plan import ExecutionPlan
from agent_studio.runtime.domain.result import ExecutionResult, StepResult
from agent_studio.orchestrator.engine import ExecutionEngine
from agent_studio.agents.planner.schemas import (
    ExecutionPlan as PlannerPlan,
    ExecutionTask,
)
from agent_studio.runtime.events.bus import EventBus
from agent_studio.models.events import EventEnvelope


class ExecutionProcessor(BaseProcessor):
    def __init__(self, engine: Optional[ExecutionEngine] = None):
        self.engine = engine or ExecutionEngine()

    async def process(
        self,
        request: ExecutionRequest,
        plan: ExecutionPlan,
        event_bus: Optional[EventBus] = None,
    ) -> ExecutionResult:
        if plan.is_slash_command:
            return ExecutionResult(run_id=request.run_id, step_results=[], success=True)

        step_results = []

        # Build PlannerPlan expected by ExecutionEngine.execute_plan
        raw_plan = plan.raw_plan_dict or {}
        if isinstance(raw_plan, dict) and "tasks" in raw_plan:
            planner_plan = PlannerPlan(**raw_plan)
        else:
            tasks = []
            for s in plan.steps:
                tasks.append(
                    ExecutionTask(
                        id=s.step_id,
                        title=s.tool_name,
                        description=s.tool_name,
                        capability_id=s.tool_name,
                        capability_type="tool",
                        inputs=s.tool_input,
                    )
                )
            planner_plan = PlannerPlan(
                goal=request.query,
                intent=request.query,
                tasks=tasks,
                expected_output="Synthesized response",
            )

        context = {"conversation_id": request.conversation_id}

        try:
            async for ev in self.engine.execute_plan(planner_plan, context):
                event_type = ev.get("event", "engine_event")
                if event_bus:
                    status = "running"
                    payload = dict(ev)

                    if event_type == "hitl_request":
                        status = "waiting_hitl"
                        payload["hitl_id"] = ev.get("request_id")
                    elif event_type in ("capability_started", "tool_started"):
                        status = "running"
                        payload["name"] = ev.get("capability") or ev.get("name")
                        payload["tool_name"] = payload.get("name")
                    elif event_type in (
                        "capability_finished",
                        "capability_completed",
                        "tool_finished",
                        "tool_completed",
                    ):
                        status = "completed"
                        payload["output"] = ev.get("result")
                    elif event_type in ("task_failed", "capability_failed"):
                        status = "error"

                    await event_bus.publish(
                        EventEnvelope(
                            event_id=(
                                ev.get("request_id")
                                if event_type == "hitl_request"
                                else f"evt_{uuid.uuid4().hex[:8]}"
                            ),
                            event_type=event_type,
                            session_id=request.session_id,
                            conversation_id=request.conversation_id,
                            run_id=request.run_id,
                            status=status,
                            payload=payload,
                        )
                    )
                if event_type in ("capability_finished", "capability_completed"):
                    step_results.append(
                        StepResult(
                            step_id=ev.get("task_id", ""),
                            output=ev.get("result"),
                            success=True,
                        )
                    )
                elif (
                    event_type == "plan_completed"
                    and not step_results
                    and ev.get("results")
                ):
                    for task_id, res in ev["results"].items():
                        step_results.append(
                            StepResult(
                                step_id=task_id,
                                output=res,
                                success=True,
                            )
                        )
                elif event_type in ("task_failed", "capability_failed"):
                    step_results.append(
                        StepResult(
                            step_id=ev.get("task_id", ""),
                            output=None,
                            success=False,
                            error=ev.get("error"),
                        )
                    )
            return ExecutionResult(
                run_id=request.run_id, step_results=step_results, success=True
            )
        except Exception as e:
            return ExecutionResult(
                run_id=request.run_id,
                step_results=step_results,
                success=False,
                error=str(e),
            )
