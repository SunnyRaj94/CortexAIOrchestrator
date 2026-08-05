import json
import uuid
import time
import asyncio
from datetime import datetime
from typing import AsyncGenerator, Dict, Any, List, Optional
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from agent_studio.providers.llm.openai_provider import OpenAIProvider
from agent_studio.models.events import EventEnvelope
from agent_studio.tools.web_search import CustomWebSearchTool
from agent_studio.core.session_queue import session_queue_manager
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.core.logging import logger
from agent_studio.core.slash_commands import slash_registry


from agent_studio.agents.planner.agent import PlannerAgent
from agent_studio.orchestrator.engine import ExecutionEngine
from agent_studio.capabilities.registry import capability_registry
from agent_studio.tools.file_system import FileSystemTool
from agent_studio.tools.shell_executor import ShellExecutorTool
from agent_studio.tools.code_executor import CodeExecutorTool


class SandboxedAgentExecutor:
    def __init__(self, agent_config: Dict[str, Any]):
        self.config = agent_config["agent"]
        self.name = self.config["name"]
        self.system_prompt = self.config.get("system_prompt", "")

        # Instantiate LLM from clean-architecture provider
        provider = OpenAIProvider()
        model_cfg = self.config["model"]
        self.llm = provider.get_model(
            model_id=model_cfg["model_id"],
            temperature=model_cfg.get("temperature", 0.0),
        )

        # Setup tools & capability registry
        self.tool = CustomWebSearchTool()
        self.tools_map = {self.tool.name: self.tool}
        self.llm_with_tools = self.llm.bind_tools([self.tool])

        # Register built-in capabilities
        capability_registry.register(FileSystemTool())
        capability_registry.register(ShellExecutorTool())
        capability_registry.register(CodeExecutorTool())

        # Setup Phase 1 Planner & Phase 2 Orchestrator Engine
        self.planner = PlannerAgent(
            model_id=model_cfg.get("model_id", "gpt-4o-mini"),
            temperature=model_cfg.get("temperature", 0.0),
        )
        self.engine = ExecutionEngine()

        # Setup session persistence
        self.session_manager = SQLiteSessionManager()


    async def run_stream(
        self, conversation_id: str, user_input: str = None
    ) -> AsyncGenerator[str, None]:
        session_id = f"ses_{uuid.uuid4().hex[:8]}"
        run_id = f"run_{uuid.uuid4().hex[:8]}"
        logger.info(
            f"Starting run_stream for conversation: {conversation_id}, session: {session_id}, run: {run_id}"
        )
        # Initialize session record in DB
        await self.session_manager.create_session(
            conversation_id, {"agent_name": self.name}
        )

        # Emit and persist agent_started
        yield await self._emit_event(
            "agent_started",
            session_id,
            conversation_id,
            run_id,
            "running",
            {"agent_name": self.name},
        )

        # Register HITL callback
        event_queue = asyncio.Queue()

        async def hitl_callback(request_id: str, tool_name: str, args: Dict[str, Any]):
            await event_queue.put(
                {
                    "event_id": request_id,
                    "event_type": "hitl_request",
                    "status": "waiting_hitl",
                    "payload": {
                        "hitl_id": request_id,
                        "prompt": f"Authorize execution of tool {tool_name} with parameters: {args}",
                    },
                }
            )

        self.tool.event_callback = hitl_callback

        messages = [SystemMessage(content=self.system_prompt)]

        # Get conversation queue
        user_msg_queue = session_queue_manager.get_queue(conversation_id)
        logger.debug(
            f"[executor] Attached to queue for conversation_id={conversation_id!r} | "
            f"active queues: {session_queue_manager.active_queue_ids()}"
        )

        # Queue initial user message if provided
        if user_input:
            logger.info(
                f"[executor] Seeding initial message | conversation_id={conversation_id!r} | message={user_input!r}"
            )
            await user_msg_queue.put(user_input)

        async def run_agent_loop():
            try:
                while True:
                    logger.debug(
                        f"[executor:loop] Waiting for next message | conversation_id={conversation_id!r}"
                    )
                    current_input = await user_msg_queue.get()
                    if current_input is None:
                        logger.info(
                            f"[executor:loop] Shutdown signal received | conversation_id={conversation_id!r}"
                        )
                        break

                    logger.info(
                        f"[executor:loop] Message received | conversation_id={conversation_id!r} | message={current_input!r}"
                    )

                    # Emit user message event first
                    await event_queue.put(
                        {
                            "event_type": "user_message",
                            "status": "completed",
                            "payload": {"role": "user", "content": current_input},
                        }
                    )

                    # ── Slash Command Interception ─────────────────────────
                    cmd_name, cmd_args = slash_registry.parse(current_input)
                    if cmd_name:
                        cmd = slash_registry.get(cmd_name)
                        if cmd:
                            logger.info(
                                f"[executor:loop] Slash command detected: {cmd_name!r} | needs_llm={cmd.needs_llm}"
                            )
                            context = {"registry": slash_registry, "messages": messages}

                            cmd_res = cmd.handler(cmd_args, context)
                            if isinstance(cmd_res, dict) and "target_agent" in cmd_res:
                                temp_cfg = cmd_res["config"].get("agent", {})
                                current_input = cmd_res["user_message"]
                                temp_system_prompt = temp_cfg.get(
                                    "system_prompt", self.system_prompt
                                )
                                messages[0] = SystemMessage(content=temp_system_prompt)

                                # Dynamically re-bind target agent's tools for this turn
                                active_llm = self.llm_with_tools
                                if "tools" in temp_cfg:
                                    # Instantiate tools for target agent if listed
                                    active_llm = self.llm.bind_tools(
                                        list(self.tools_map.values())
                                    )
                                logger.info(
                                    f"[executor:loop] Switched to agent '{temp_cfg.get('name', 'Custom')}' for single turn"
                                )
                            elif not cmd.needs_llm and isinstance(cmd_res, list):
                                # Direct command — emit payloads immediately, skip LLM
                                for direct_evt in cmd_res:
                                    await event_queue.put(direct_evt)
                                await event_queue.put(
                                    {
                                        "event_type": "agent_finished",
                                        "status": "completed",
                                        "payload": {},
                                    }
                                )
                                continue  # back to waiting for next message
                            elif isinstance(cmd_res, str) and cmd_res.startswith(
                                "[SLASH_ERROR]"
                            ):
                                err_msg = cmd_res.replace("[SLASH_ERROR] ", "")
                                await event_queue.put(
                                    {
                                        "event_type": "system_message",
                                        "status": "completed",
                                        "payload": {
                                            "text": err_msg,
                                            "source": "slash_command:error",
                                        },
                                    }
                                )
                                await event_queue.put(
                                    {
                                        "event_type": "agent_finished",
                                        "status": "completed",
                                        "payload": {},
                                    }
                                )
                                continue
                            else:
                                current_input = str(cmd_res)
                        else:
                            logger.warning(
                                f"[executor:loop] Unknown slash command: {cmd_name!r}"
                            )
                            await event_queue.put(
                                {
                                    "event_type": "system_message",
                                    "status": "completed",
                                    "payload": {
                                        "text": f"Unknown command `{cmd_name}`. Type `/help` to see available commands.",
                                        "source": "slash_command:unknown",
                                    },
                                }
                            )
                            await event_queue.put(
                                {
                                    "event_type": "agent_finished",
                                    "status": "completed",
                                    "payload": {},
                                }
                            )
                            continue
                    # ──────────────────────────────────────────────────────

                    messages.append(HumanMessage(content=current_input))

                    # Generate stable event ID for LLM stream
                    response_evt_id = f"evt_response_{uuid.uuid4().hex[:12]}"
                    full_content = ""
                    full_chunk = None

                    logger.debug(
                        f"[executor:loop] Starting LLM astream | conversation_id={conversation_id!r} | response_evt_id={response_evt_id}"
                    )
                    active_llm = (
                        active_llm if "active_llm" in locals() else self.llm_with_tools
                    )
                    async for chunk in active_llm.astream(messages):
                        full_chunk = chunk if full_chunk is None else full_chunk + chunk

                        if chunk.content:
                            full_content += chunk.content
                            await event_queue.put(
                                {
                                    "event_id": response_evt_id,
                                    "event_type": "agent_response",
                                    "status": "running",
                                    "payload": {"content": full_content},
                                }
                            )

                    tool_calls = (
                        getattr(full_chunk, "tool_calls", []) if full_chunk else []
                    )
                    logger.info(
                        f"[executor:loop] LLM stream complete | conversation_id={conversation_id!r} | content_length={len(full_content)} | tool_calls={len(tool_calls)}"
                    )

                    if full_chunk:
                        messages.append(full_chunk)
                    else:
                        messages.append(AIMessage(content=full_content))

                    # Update status of response block to completed
                    if full_content:
                        await event_queue.put(
                            {
                                "event_id": response_evt_id,
                                "event_type": "agent_response",
                                "status": "completed",
                                "payload": {"content": full_content},
                            }
                        )

                    # Trigger tool call loops if returned by LLM
                    if tool_calls:
                        for tc in tool_calls:
                            if isinstance(tc, dict):
                                name = tc.get("name")
                                args = tc.get("args", {})
                                call_id = tc.get("id") or f"call_{uuid.uuid4().hex[:8]}"
                            else:
                                name = getattr(tc, "name", None)
                                args = getattr(tc, "args", {})
                                call_id = (
                                    getattr(tc, "id", None)
                                    or f"call_{uuid.uuid4().hex[:8]}"
                                )

                            if name:
                                tool_evt_id = f"evt_tool_{uuid.uuid4().hex[:12]}"
                                await event_queue.put(
                                    {
                                        "event_id": tool_evt_id,
                                        "event_type": "tool_started",
                                        "status": "running",
                                        "payload": {"tool_name": name, "input": args},
                                    }
                                )

                                if name in self.tools_map:
                                    if isinstance(args, str):
                                        try:
                                            parsed_args = (
                                                json.loads(args) if args.strip() else {}
                                            )
                                        except json.JSONDecodeError:
                                            parsed_args = {}
                                    elif isinstance(args, dict):
                                        parsed_args = args
                                    else:
                                        parsed_args = {}

                                    if name == "web_search" and not parsed_args.get(
                                        "query"
                                    ):
                                        parsed_args["query"] = current_input

                                    # Measure tool duration
                                    start_time = time.time()

                                    # Invoke tool (will trigger HITL wait inside tool execution)
                                    result = await self.tools_map[name].ainvoke(
                                        parsed_args
                                    )

                                    duration_ms = int((time.time() - start_time) * 1000)

                                    # Emit transition to tool_completed sharing the same tool_evt_id
                                    await event_queue.put(
                                        {
                                            "event_id": tool_evt_id,
                                            "event_type": "tool_completed",
                                            "status": "completed",
                                            "payload": {
                                                "tool_name": name,
                                                "input": parsed_args,
                                                "output": str(result),
                                                "duration_ms": duration_ms,
                                            },
                                        }
                                    )

                                    # Retrieve potential hitl request resolution status
                                    from agent_studio.core.hitl import hitl_manager

                                    for req_id in list(
                                        hitl_manager.pending_requests.keys()
                                    ):
                                        req = hitl_manager.get_request(req_id)
                                        if (
                                            req
                                            and req["tool_name"] == name
                                            and req["args"] == parsed_args
                                        ):
                                            await event_queue.put(
                                                {
                                                    "event_id": req_id,
                                                    "event_type": "hitl_request",
                                                    "status": (
                                                        "completed"
                                                        if req["approved"]
                                                        else "failed"
                                                    ),
                                                    "payload": {
                                                        "hitl_id": req_id,
                                                        "prompt": f"Authorize execution of tool {name} with parameters: {parsed_args}",
                                                    },
                                                }
                                            )

                                    # Add tool output to conversation context
                                    tool_msg = ToolMessage(
                                        content=str(result), tool_call_id=call_id
                                    )
                                    messages.append(tool_msg)

                                    # Run model on tool outputs (emitting final agent_response)
                                    tool_resp_evt_id = (
                                        f"evt_response_tool_{uuid.uuid4().hex[:12]}"
                                    )
                                    tool_resp_content = ""
                                    async for (
                                        final_chunk
                                    ) in self.llm_with_tools.astream(messages):
                                        if final_chunk.content:
                                            tool_resp_content += final_chunk.content
                                            await event_queue.put(
                                                {
                                                    "event_id": tool_resp_evt_id,
                                                    "event_type": "agent_response",
                                                    "status": "running",
                                                    "payload": {
                                                        "content": tool_resp_content
                                                    },
                                                }
                                            )
                                    messages.append(
                                        AIMessage(content=tool_resp_content)
                                    )

                                    # Finalize tool response block
                                    if tool_resp_content:
                                        await event_queue.put(
                                            {
                                                "event_id": tool_resp_evt_id,
                                                "event_type": "agent_response",
                                                "status": "completed",
                                                "payload": {
                                                    "content": tool_resp_content
                                                },
                                            }
                                        )
                                else:
                                    # Tool failed (unregistered)
                                    await event_queue.put(
                                        {
                                            "event_id": tool_evt_id,
                                            "event_type": "tool_failed",
                                            "status": "failed",
                                            "payload": {
                                                "tool_name": name,
                                                "input": args,
                                                "error": f"Tool {name} not found",
                                            },
                                        }
                                    )

                    await event_queue.put(
                        {
                            "event_type": "agent_finished",
                            "status": "completed",
                            "payload": {},
                        }
                    )

            except Exception as e:
                import traceback

                logger.error(
                    f"[executor:loop] EXCEPTION in agent loop | conversation_id={conversation_id!r} | "
                    f"error={str(e)} | traceback={traceback.format_exc()}"
                )
                await event_queue.put(
                    {
                        "event_type": "exception",
                        "status": "failed",
                        "payload": {"error": str(e)},
                    }
                )
            finally:
                logger.debug(
                    f"[executor:loop] Loop exiting (finally) | conversation_id={conversation_id!r}"
                )
                await event_queue.put(None)

        loop_task = asyncio.create_task(run_agent_loop())

        try:
            while True:
                evt = await event_queue.get()
                if evt is None:
                    break

                custom_evt_id = evt.get("event_id")
                yield await self._emit_event(
                    evt["event_type"],
                    session_id,
                    conversation_id,
                    run_id,
                    evt["status"],
                    evt["payload"],
                    event_id=custom_evt_id,
                )
        finally:
            loop_task.cancel()
            session_queue_manager.remove_queue(conversation_id)

    async def _emit_event(
        self,
        event_type: str,
        session_id: str,
        conversation_id: str,
        run_id: str,
        status: str,
        payload: Dict[str, Any],
        event_id: Optional[str] = None,
    ) -> str:
        envelope = EventEnvelope(
            event_id=event_id or f"evt_{uuid.uuid4().hex[:12]}",
            session_id=session_id,
            conversation_id=conversation_id,
            run_id=run_id,
            event_type=event_type,
            status=status,
            payload=payload,
        )
        # Persist event logs directly to database
        try:
            await self.session_manager.add_event(conversation_id, envelope)
        except Exception as e:
            logger.warning(
                f"[executor:_emit_event] Failed to save event {envelope.event_id}: {e}"
            )

        return f"event: message\ndata: {envelope.model_dump_json()}\n\n"
