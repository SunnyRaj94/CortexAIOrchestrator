import json
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage
from agent_studio.providers.llm.openai_provider import OpenAIProvider
from agent_studio.capabilities.registry import capability_registry
from agent_studio.agents.planner.prompt import PLANNER_SYSTEM_PROMPT
from agent_studio.agents.planner.schemas import ExecutionPlan

class PlannerAgent:
    def __init__(self, model_id: str = "gpt-4o-mini", temperature: float = 0.0):
        provider = OpenAIProvider()
        self.llm = provider.get_model(model_id=model_id, temperature=temperature)

    async def generate_plan(self, user_query: str) -> ExecutionPlan:
        capabilities_text = capability_registry.discover_formatted_prompt()
        prompt = PLANNER_SYSTEM_PROMPT.format(capabilities=capabilities_text)
        
        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content=user_query)
        ]
        
        response = await self.llm.ainvoke(messages)
        content = str(response.content).strip()
        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "").strip()
        elif content.startswith("```"):
            content = content.replace("```", "").strip()
        
        data = json.loads(content)
        return ExecutionPlan(**data)
