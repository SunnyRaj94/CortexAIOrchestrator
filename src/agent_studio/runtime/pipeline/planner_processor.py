import uuid
from typing import Optional
from agent_studio.runtime.pipeline.base import BaseProcessor
from agent_studio.runtime.domain.request import ExecutionRequest
from agent_studio.runtime.domain.plan import ExecutionPlan, StepDefinition
from agent_studio.agents.planner.agent import PlannerAgent
from agent_studio.runtime.events.bus import EventBus
from agent_studio.models.events import EventEnvelope


class PlannerProcessor(BaseProcessor):
    def __init__(self, planner_agent: Optional[PlannerAgent] = None):
        self.planner_agent = planner_agent or PlannerAgent()

    async def process(
        self, request: ExecutionRequest, event_bus: Optional[EventBus] = None
    ) -> ExecutionPlan:
        # Emit planning status event
        if event_bus:
            await event_bus.publish(
                EventEnvelope(
                    event_id=f"evt_{uuid.uuid4().hex[:8]}",
                    event_type="agent_status",
                    session_id=request.session_id,
                    conversation_id=request.conversation_id,
                    run_id=request.run_id,
                    status="planning",
                    payload={"message": "Analyzing query and planning actions..."},
                )
            )

        plan_obj = await self.planner_agent.generate_plan(
            user_query=request.query, chat_history=request.chat_history
        )

        raw_plan = (
            plan_obj.model_dump()
            if hasattr(plan_obj, "model_dump")
            else plan_obj.__dict__
        )

        steps = []
        raw_tasks = raw_plan.get("tasks") or raw_plan.get("steps", [])
        for raw_step in raw_tasks:
            steps.append(
                StepDefinition(
                    step_id=raw_step.get("id") or raw_step.get("step_id", "step"),
                    tool_name=raw_step.get("capability_id")
                    or raw_step.get("tool_name", ""),
                    tool_input=raw_step.get("inputs")
                    or raw_step.get("parameters")
                    or raw_step.get("tool_input", {}),
                )
            )

        return ExecutionPlan(
            plan_id=raw_plan.get("plan_id", f"plan_{request.run_id}"),
            steps=steps,
            is_slash_command=False,
            raw_plan_dict=raw_plan,
        )
