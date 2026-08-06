import json
from typing import Dict, Any, Optional
from langchain_core.messages import SystemMessage, HumanMessage
from agent_studio.providers.llm.openai_provider import OpenAIProvider
from agent_studio.capabilities.registry import capability_registry
from agent_studio.agents.planner.prompt import PLANNER_SYSTEM_PROMPT
from agent_studio.agents.planner.schemas import ExecutionPlan


class PlannerAgent:
    def __init__(self, model_id: str = "gpt-4o-mini", temperature: float = 0.0):
        provider = OpenAIProvider()
        self.llm = provider.get_model(model_id=model_id, temperature=temperature)

    async def generate_plan(
        self, user_query: str, chat_history: Optional[list] = None
    ) -> ExecutionPlan:
        capabilities_text = capability_registry.discover_formatted_prompt()
        prompt = PLANNER_SYSTEM_PROMPT.format(capabilities=capabilities_text)

        messages = [SystemMessage(content=prompt)]

        # Include past chat history messages if provided (excluding SystemMessage)
        if chat_history:
            for m in chat_history:
                if not isinstance(m, SystemMessage):
                    messages.append(m)

        # Add current user query if not already the last message in chat_history
        if not chat_history or (
            chat_history and getattr(chat_history[-1], "content", "") != user_query
        ):
            messages.append(HumanMessage(content=user_query))

        response = await self.llm.ainvoke(messages)
        content = str(response.content).strip()
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()

        # Extract outer JSON object
        start_idx = content.find("{")
        end_idx = content.rfind("}")
        if start_idx != -1 and end_idx != -1:
            content = content[start_idx : end_idx + 1]

        try:
            data = json.loads(content)
            return ExecutionPlan(**data)
        except Exception:
            # Fallback execution plan if LLM produces conversational text instead of raw JSON
            from agent_studio.agents.planner.schemas import ExecutionTask

            task_id = "task_001"
            target_agent = "session_context_qa"
            return ExecutionPlan(
                goal=user_query,
                intent="general_inquiry",
                tasks=[
                    ExecutionTask(
                        id=task_id,
                        title="Direct Q&A",
                        description=f"Process user query directly: {user_query}",
                        capability_id=target_agent,
                        capability_type="tool",
                        inputs={"query": user_query},
                    )
                ],
                expected_output="Direct answer to user query",
            )
