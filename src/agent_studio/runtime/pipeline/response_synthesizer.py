import uuid
from typing import Optional, Any
from agent_studio.runtime.pipeline.base import BaseProcessor
from agent_studio.runtime.domain.request import ExecutionRequest
from agent_studio.runtime.domain.plan import ExecutionPlan
from agent_studio.runtime.domain.result import ExecutionResult
from agent_studio.runtime.domain.response import AgentResponse
from agent_studio.providers.llm.openai_provider import OpenAIProvider
from agent_studio.runtime.events.bus import EventBus
from agent_studio.models.events import EventEnvelope


class ResponseSynthesizer(BaseProcessor):
    def __init__(self, llm: Optional[Any] = None):
        if not llm:
            provider = OpenAIProvider()
            self.llm = provider.get_model(model_id="gpt-4o-mini", temperature=0.0)
        else:
            self.llm = llm

    async def process(
        self,
        request: ExecutionRequest,
        plan: ExecutionPlan,
        result: ExecutionResult,
        event_bus: Optional[EventBus] = None,
    ) -> AgentResponse:
        if plan.is_slash_command:
            content = plan.slash_response or "Slash command processed successfully."
        elif not result.step_results:
            content = "I could not find any execution steps to run for your request."
        else:
            import json

            outputs_dict = {r.step_id: r.output for r in result.step_results}
            outputs_str = json.dumps(outputs_dict, default=str, indent=2)
            prompt = f"""User Request: {request.query}
Execution Task Outputs: {outputs_str}

Provide a clear, direct, polite, well-structured markdown response to answer the user's request based on the execution outputs above.
CRITICAL INSTRUCTIONS:
- Return ONLY the final answer intended for the end user.
- Do NOT output any "Execution Summary", "Status", "Agent Used", or internal debugging details.
- Do NOT output raw JSON dictionaries."""
            response_msg = await self.llm.ainvoke(prompt)
            content = (
                response_msg.content
                if hasattr(response_msg, "content")
                else str(response_msg)
            )

        if event_bus:
            # Emit agent_completed event for pipeline completion checks
            await event_bus.publish(
                EventEnvelope(
                    event_id=f"evt_{uuid.uuid4().hex[:8]}",
                    event_type="agent_completed",
                    session_id=request.conversation_id,
                    conversation_id=request.conversation_id,
                    run_id=request.run_id,
                    status="completed",
                    payload={"content": content},
                )
            )
            # Emit legacy agent_response event for UI rendering
            await event_bus.publish(
                EventEnvelope(
                    event_id=f"evt_{uuid.uuid4().hex[:8]}",
                    event_type="agent_response",
                    session_id=request.conversation_id,
                    conversation_id=request.conversation_id,
                    run_id=request.run_id,
                    status="completed",
                    payload={"content": content},
                )
            )
            # Emit agent_finished event for DB history hydration
            await event_bus.publish(
                EventEnvelope(
                    event_id=f"evt_{uuid.uuid4().hex[:8]}",
                    event_type="agent_finished",
                    session_id=request.conversation_id,
                    conversation_id=request.conversation_id,
                    run_id=request.run_id,
                    status="completed",
                    payload={"response": content},
                )
            )

        return AgentResponse(content=content, artifacts=[], metadata={})
