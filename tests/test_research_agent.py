import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from agent_studio.agents.research import ResearchAgent


@pytest.mark.asyncio
async def test_research_agent_simple_execution():
    with (
        patch(
            "agent_studio.tools.web_search.WebSearchTool.execute",
            new_callable=AsyncMock,
        ) as mock_search,
        patch(
            "langchain_openai.ChatOpenAI.ainvoke", new_callable=AsyncMock
        ) as mock_llm,
    ):

        mock_search.return_value = {
            "status": "success",
            "results": [{"title": "Python 3.12", "snippet": "Released Oct 2023"}],
        }

        mock_resp = MagicMock()
        mock_resp.content = "Python 3.12 was released in October 2023."
        mock_llm.return_value = mock_resp

        agent = ResearchAgent()
        res = await agent.execute_research(
            query="Python 3.12 release date", depth="simple"
        )

        assert res["status"] == "success"
        assert "summary" in res
        assert res["depth"] == "simple"
