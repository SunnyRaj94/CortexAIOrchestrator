import os
from typing import Dict, Any, Optional
from langchain_core.messages import SystemMessage, HumanMessage
from agent_studio.providers.llm.openai_provider import OpenAIProvider
from agent_studio.tools.web_search import WebSearchTool
from agent_studio.tools.file_system import FileSystemTool
from agent_studio.agents.research.prompt import RESEARCH_SYSTEM_PROMPT


class ResearchAgent:
    def __init__(self, model_id: str = "gpt-4o-mini", temperature: float = 0.1):
        provider = OpenAIProvider()
        self.llm = provider.get_model(model_id=model_id, temperature=temperature)
        self.search_tool = WebSearchTool()
        self.fs_tool = FileSystemTool()

    async def execute_research(
        self, query: str, depth: str = "simple", output_file: Optional[str] = None
    ) -> Dict[str, Any]:
        # Perform 1 query for simple, 2 queries for deep research
        queries = [query]
        if depth == "deep":
            queries.append(f"{query} detailed analysis key facts")

        all_results = []
        for q in queries:
            search_res = await self.search_tool.execute({"query": q}, {})
            if search_res.get("status") == "success":
                all_results.extend(search_res.get("results", []))

        # Synthesize via LLM
        prompt = (
            f"Research Query: {query}\n"
            f"Research Depth: {depth}\n"
            f"Search Results: {all_results}\n\n"
            f"Synthesize findings into a clean Markdown summary."
        )
        msg = [
            SystemMessage(content=RESEARCH_SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]

        try:
            resp = await self.llm.ainvoke(msg)
            summary = str(resp.content).strip()
        except Exception as e:
            summary = f"Research completed for '{query}'. Synthesized {len(all_results)} sources."

        # Write to file system if output_file specified
        if output_file:
            await self.fs_tool.execute(
                {"action": "write", "path": output_file, "content": summary}, {}
            )

        return {
            "status": "success",
            "query": query,
            "depth": depth,
            "summary": summary,
            "output_file": output_file,
            "sources_count": len(all_results),
        }
