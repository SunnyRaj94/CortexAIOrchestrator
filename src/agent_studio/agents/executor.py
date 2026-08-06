import json
import uuid
import time
import asyncio
from pathlib import Path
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
from agent_studio.tools import register_all_builtins
from agent_studio.agents import register_all_agents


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

        # Auto-register all built-in tool and sub-agent capabilities
        register_all_builtins()
        register_all_agents()

        # Build tools_map and bind tools to LLM
        from agent_studio.capabilities.registry import capability_registry

        self.tools_map = {cap.id: cap for cap in capability_registry.list_all()}
        if self.tools_map:
            try:
                tools_list = [
                    cap.to_openai_tool() if hasattr(cap, "to_openai_tool") else cap
                    for cap in self.tools_map.values()
                ]
                self.llm_with_tools = self.llm.bind_tools(tools_list)
            except Exception:
                self.llm_with_tools = self.llm
        else:
            self.llm_with_tools = self.llm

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

        messages = [SystemMessage(content=self.system_prompt)]

        # Hydrate past conversation history via abstracted SessionManagerInterface
        past_history = await self.session_manager.get_chat_history(conversation_id)
        if past_history:
            messages.extend(past_history)
            logger.info(
                f"[executor] Hydrated {len(past_history)} past messages for conversation_id={conversation_id!r}"
            )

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

                    user_text = ""
                    file_ids = []
                    if isinstance(current_input, dict):
                        user_text = current_input.get("message", "")
                        file_ids = current_input.get("file_ids", [])
                    else:
                        user_text = str(current_input)

                    from agent_studio.core.file_parser import FileParserService

                    session_files_dir = (
                        Path("data/sessions") / conversation_id / "files"
                    )
                    file_contexts = []
                    if session_files_dir.exists():
                        all_session_files = sorted(
                            session_files_dir.glob("*"),
                            key=lambda p: p.stat().st_mtime,
                            reverse=True,
                        )
                        target_files = []
                        if file_ids:
                            target_files = [
                                p
                                for p in all_session_files
                                if any(fid in p.name for fid in file_ids)
                            ]
                        elif all_session_files and "[Attached:" in user_text:
                            # If UI attached a file in user_text, select the single latest uploaded file
                            target_files = [all_session_files[0]]

                        if target_files and (
                            "rag_agent" in user_text.lower()
                            or "/rag" in user_text.lower()
                        ):
                            user_text += (
                                f"\nFile Path: {str(target_files[0].resolve())}"
                            )
                        else:
                            for fpath in target_files:
                                doc = FileParserService.parse_file(fpath.name, fpath)
                                file_contexts.append(
                                    f"[File: {doc.filename} | ID: {doc.file_id}]\n{doc.text_content}"
                                )

                            if file_contexts:
                                context_block = (
                                    "\n\n--- ATTACHED FILE CONTEXT ---\n"
                                    + "\n\n".join(file_contexts)
                                    + "\n-----------------------------\n"
                                )
                                user_text += context_block

                    log_preview = (
                        user_text[:150] + "..." if len(user_text) > 150 else user_text
                    )
                    logger.info(
                        f"[executor:loop] Message received | conversation_id={conversation_id!r} | message={log_preview!r}"
                    )

                    # Emit user message event first
                    await event_queue.put(
                        {
                            "event_type": "user_message",
                            "status": "completed",
                            "payload": {"role": "user", "content": user_text},
                        }
                    )

                    # ── Slash Command Interception ─────────────────────────
                    current_input = user_text
                    is_targeted_agent = False
                    cmd_name, cmd_args = slash_registry.parse(user_text)
                    if cmd_name:
                        cmd = slash_registry.get(cmd_name)
                        if cmd:
                            logger.info(
                                f"[executor:loop] Slash command detected: {cmd_name!r} | needs_llm={cmd.needs_llm}"
                            )
                            context = {"registry": slash_registry, "messages": messages}

                            cmd_res = cmd.handler(cmd_args, context)
                            if isinstance(cmd_res, dict) and "target_agent" in cmd_res:
                                is_targeted_agent = True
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
                                    tools_list = [
                                        (
                                            cap.to_openai_tool()
                                            if hasattr(cap, "to_openai_tool")
                                            else cap
                                        )
                                        for cap in self.tools_map.values()
                                    ]
                                    active_llm = self.llm.bind_tools(tools_list)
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
                    # ── Phase 1: Planning ──────────────────────────────────────────
                    # Keep query concise for PlannerAgent to prevent LLM compute errors on long documents
                    planner_query = (
                        current_input
                        if len(current_input) < 3000
                        else current_input[:3000]
                        + "\n[... truncated file context for planner ...]"
                    )

                    await event_queue.put(
                        {
                            "event_type": "planner_started",
                            "status": "running",
                            "payload": {"query": planner_query},
                        }
                    )

                    try:
                        if (
                            is_targeted_agent
                            and isinstance(cmd_res, dict)
                            and "target_agent" in cmd_res
                        ):
                            target_agent_id = cmd_res["target_agent"]
                            from agent_studio.agents.planner.schemas import (
                                ExecutionPlan,
                                ExecutionTask,
                            )

                            plan = ExecutionPlan(
                                goal=f"Execute query directly via {target_agent_id}",
                                intent="Direct Agent Execution",
                                needs_hitl=False,
                                tasks=[
                                    ExecutionTask(
                                        id=f"task_{target_agent_id}",
                                        title=f"Execute {target_agent_id}",
                                        description=f"Run user query via target agent {target_agent_id}",
                                        capability_id=target_agent_id,
                                        capability_type="agent",
                                        inputs={"query": current_input},
                                        dependencies=[],
                                        requires_hitl=False,
                                    )
                                ],
                                expected_output=f"Direct output from {target_agent_id}",
                            )
                        else:
                            plan = await self.planner.generate_plan(
                                planner_query, chat_history=messages
                            )
                    except Exception as plan_err:
                        logger.error(
                            f"[executor:planner] Failed to generate plan: {plan_err}"
                        )
                        await event_queue.put(
                            {
                                "event_type": "planner_failed",
                                "status": "error",
                                "payload": {"error": str(plan_err)},
                            }
                        )
                        continue

                    await event_queue.put(
                        {
                            "event_type": "plan_generated",
                            "status": "completed",
                            "payload": plan.model_dump(),
                        }
                    )

                    # ── Phase 2: Execution Engine ───────────────────────────
                    final_outputs = []
                    async for evt in self.engine.execute_plan(
                        plan, context={"conversation_id": conversation_id}
                    ):
                        evt_type = evt.get("event")
                        if evt_type == "hitl_request":
                            await event_queue.put(
                                {
                                    "event_id": evt.get("request_id"),
                                    "event_type": "hitl_request",
                                    "status": "waiting_hitl",
                                    "payload": {
                                        "hitl_id": evt.get("request_id"),
                                        "task_id": evt.get("task_id"),
                                        "capability": evt.get("capability"),
                                        "inputs": evt.get("inputs"),
                                        "prompt": evt.get("prompt"),
                                    },
                                }
                            )
                        elif evt_type == "capability_started":
                            await event_queue.put(
                                {
                                    "event_type": "tool_started",
                                    "status": "running",
                                    "payload": {
                                        "task_id": evt.get("task_id"),
                                        "capability": evt.get("capability"),
                                    },
                                }
                            )
                        elif evt_type == "capability_finished":
                            res = evt.get("result", {})
                            final_outputs.append(res)
                            await event_queue.put(
                                {
                                    "event_type": "tool_finished",
                                    "status": "completed",
                                    "payload": {
                                        "task_id": evt.get("task_id"),
                                        "result": res,
                                    },
                                }
                            )
                        elif evt_type == "task_skipped":
                            await event_queue.put(
                                {
                                    "event_type": "tool_skipped",
                                    "status": "completed",
                                    "payload": {
                                        "task_id": evt.get("task_id"),
                                        "reason": evt.get("reason"),
                                    },
                                }
                            )
                        elif evt_type == "task_failed":
                            await event_queue.put(
                                {
                                    "event_type": "tool_error",
                                    "status": "error",
                                    "payload": {
                                        "task_id": evt.get("task_id"),
                                        "error": evt.get("error"),
                                    },
                                }
                            )

                    # Synthesize final Markdown response using LLM
                    try:
                        has_context_qa = any(
                            getattr(t, "capability_id", "") == "session_context_qa"
                            for t in plan.tasks
                        )
                        if not plan.tasks or has_context_qa:
                            # Direct Q&A from conversation history & attached document context
                            synth_msg = messages
                        else:
                            synth_prompt = f"""User Request: {current_input}
Execution Goal: {plan.goal}
Execution Task Outputs: {json.dumps(final_outputs, default=str, indent=2)}

Provide a clear, direct, well-structured, and helpful Markdown answer to the user's request based on the execution task outputs above. Do NOT output raw JSON dictionaries. Use markdown headers, bullet points, and formatting."""
                            synth_msg = [
                                SystemMessage(
                                    content="You format agent execution results into clean, beautiful Markdown answers."
                                ),
                                HumanMessage(content=synth_prompt),
                            ]

                        synth_response = await self.llm.ainvoke(synth_msg)
                        final_content = str(synth_response.content).strip()
                    except Exception as synth_err:
                        logger.warning(f"[executor] Synthesis failed: {synth_err}")
                        final_content = (
                            f"Execution completed for goal: {plan.goal}\n\nOutputs:\n"
                            + json.dumps(final_outputs, default=str, indent=2)
                        )

                    response_evt_id = f"evt_response_{uuid.uuid4().hex[:12]}"
                    await event_queue.put(
                        {
                            "event_id": response_evt_id,
                            "event_type": "agent_response",
                            "status": "completed",
                            "payload": {"content": final_content},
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
