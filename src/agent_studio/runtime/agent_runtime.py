import uuid
import asyncio
from typing import AsyncGenerator, Dict, Any, Union, Optional
from agent_studio.runtime.events.bus import EventBus
from agent_studio.runtime.events.subscribers.sse_subscriber import SSESubscriber
from agent_studio.runtime.events.subscribers.sqlite_subscriber import SQLiteSubscriber
from agent_studio.runtime.pipeline.input_processor import InputProcessor
from agent_studio.runtime.pipeline.slash_processor import SlashProcessor
from agent_studio.runtime.pipeline.planner_processor import PlannerProcessor
from agent_studio.runtime.pipeline.execution_processor import ExecutionProcessor
from agent_studio.runtime.pipeline.response_synthesizer import ResponseSynthesizer
from agent_studio.models.events import EventEnvelope
from agent_studio.core.session_queue import session_queue_manager
from agent_studio.core.logging import logger


class AgentRuntime:
    def __init__(self, agent_config: Dict[str, Any]):
        self.agent_config = agent_config

        # Auto-register capabilities
        from agent_studio.tools import register_all_builtins
        from agent_studio.agents import register_all_agents

        register_all_builtins()
        register_all_agents()

        self.input_processor = InputProcessor()
        self.slash_processor = SlashProcessor()
        self.planner_processor = PlannerProcessor()
        self.execution_processor = ExecutionProcessor()
        self.response_synthesizer = ResponseSynthesizer()

    async def run_stream(
        self,
        conversation_id: str,
        user_input: Optional[Union[str, Dict[str, Any]]] = None,
    ) -> AsyncGenerator[str, None]:
        session_id = conversation_id
        run_id = f"run_{uuid.uuid4().hex[:8]}"

        event_bus = EventBus()
        sse_subscriber = SSESubscriber()
        sqlite_subscriber = SQLiteSubscriber()

        event_bus.subscribe(sse_subscriber.handle_event)
        event_bus.subscribe(sqlite_subscriber.handle_event)

        # Initialize session in DB so list_conversations finds it
        await sqlite_subscriber.session_manager.create_session(
            session_id,
            {
                "agent_name": self.agent_config.get("agent", {}).get(
                    "name", "GlobalPlannerAgent"
                )
            },
        )

        user_msg_queue = session_queue_manager.get_queue(conversation_id)
        if user_input:
            await user_msg_queue.put(user_input)

        # 1. Start event
        await event_bus.publish(
            EventEnvelope(
                event_id=f"evt_{uuid.uuid4().hex[:8]}",
                event_type="agent_started",
                session_id=session_id,
                conversation_id=conversation_id,
                run_id=run_id,
                status="running",
                payload={
                    "agent_name": self.agent_config.get("agent", {}).get(
                        "name", "Agent"
                    )
                },
            )
        )

        async def _pipeline_task():
            try:
                while True:
                    # Non-blocking check for queue or wait for next message
                    try:
                        current_input = await asyncio.wait_for(
                            user_msg_queue.get(), timeout=0.5
                        )
                    except asyncio.TimeoutError:
                        # Break loop if queue is empty and initial work completed
                        if user_msg_queue.empty():
                            break
                        continue

                    if current_input is None:
                        break

                    req = await self.input_processor.process(
                        conversation_id=conversation_id,
                        session_id=session_id,
                        run_id=run_id,
                        user_input=current_input,
                        agent_config=self.agent_config,
                    )

                    plan = await self.slash_processor.process(req)
                    if not plan:
                        plan = await self.planner_processor.process(
                            req, event_bus=event_bus
                        )
                        result = await self.execution_processor.process(
                            req, plan=plan, event_bus=event_bus
                        )
                    elif not plan.is_slash_command:
                        result = await self.execution_processor.process(
                            req, plan=plan, event_bus=event_bus
                        )
                    else:
                        from agent_studio.runtime.domain.result import ExecutionResult

                        result = ExecutionResult(
                            run_id=run_id, step_results=[], success=True
                        )

                    await self.response_synthesizer.process(
                        req, plan=plan, result=result, event_bus=event_bus
                    )
            except Exception as e:
                logger.error(
                    f"[AgentRuntime] Pipeline execution error: {e}", exc_info=True
                )
                await event_bus.publish(
                    EventEnvelope(
                        event_id=f"evt_{uuid.uuid4().hex[:8]}",
                        event_type="agent_failed",
                        session_id=session_id,
                        conversation_id=conversation_id,
                        run_id=run_id,
                        status="failed",
                        payload={"error": str(e)},
                    )
                )
            finally:
                session_queue_manager.remove_queue(conversation_id)
                await sse_subscriber.close()

        task = asyncio.create_task(_pipeline_task())

        async for sse_chunk in sse_subscriber.get_event_stream():
            yield sse_chunk

        await task
