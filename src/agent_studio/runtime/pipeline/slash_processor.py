from typing import Optional
from agent_studio.runtime.pipeline.base import BaseProcessor
from agent_studio.runtime.domain.request import ExecutionRequest
from agent_studio.runtime.domain.plan import ExecutionPlan, StepDefinition
from agent_studio.core.slash_commands import slash_registry


class SlashProcessor(BaseProcessor):
    async def process(self, request: ExecutionRequest) -> Optional[ExecutionPlan]:
        raw_input = request.metadata.get("raw_user_input", request.query).strip()
        cmd_name, args = slash_registry.parse(raw_input)
        if not cmd_name:
            return None

        cmd = slash_registry.get(cmd_name)
        if not cmd:
            return None

        context = {
            "conversation_id": request.conversation_id,
            "registry": slash_registry,
        }

        import inspect

        if inspect.iscoroutinefunction(cmd.handler):
            events_or_text = await cmd.handler(args, context)
        else:
            events_or_text = cmd.handler(args, context)

        # Handle target_agent delegation dict (e.g. /agent or /agents rag_agent <message>)
        if isinstance(events_or_text, dict) and "target_agent" in events_or_text:
            target_agent_id = events_or_text["target_agent"]
            user_message = events_or_text.get("user_message", request.query)

            # Update request query so downstream synthesis uses the actual user query
            request.query = user_message

            is_delete_op = any(
                w in user_message.lower() for w in ["delete", "remove", "drop", "purge"]
            )
            return ExecutionPlan(
                plan_id=f"plan_agent_{request.run_id}",
                steps=[
                    StepDefinition(
                        step_id=f"task_{target_agent_id}",
                        tool_name=target_agent_id,
                        tool_input={"query": user_message},
                    )
                ],
                is_slash_command=False,
                raw_plan_dict={
                    "goal": f"Execute query directly via {target_agent_id}",
                    "intent": user_message,
                    "tasks": [
                        {
                            "id": f"task_{target_agent_id}",
                            "title": f"Execute {target_agent_id}",
                            "description": f"Run user query via target agent {target_agent_id}",
                            "capability_id": target_agent_id,
                            "capability_type": "agent",
                            "inputs": {"query": user_message},
                            "requires_hitl": is_delete_op,
                        }
                    ],
                    "expected_output": f"Direct output from {target_agent_id}",
                },
            )

        response_text = ""
        if isinstance(events_or_text, str):
            response_text = events_or_text
        elif isinstance(events_or_text, list):
            texts = []
            for item in events_or_text:
                if isinstance(item, dict):
                    payload = item.get("payload", {})
                    if isinstance(payload, dict) and "content" in payload:
                        texts.append(str(payload["content"]))
                    elif isinstance(item, dict) and "content" in item:
                        texts.append(str(item["content"]))
                    else:
                        texts.append(str(item))
                else:
                    texts.append(str(item))
            response_text = "\n\n".join(texts)
        elif isinstance(events_or_text, dict):
            payload = events_or_text.get("payload", {})
            if isinstance(payload, dict) and "content" in payload:
                response_text = str(payload["content"])
            else:
                response_text = str(events_or_text)
        else:
            response_text = str(events_or_text)

        return ExecutionPlan(
            plan_id=f"slash_{request.run_id}",
            steps=[],
            is_slash_command=True,
            slash_response=response_text,
        )
