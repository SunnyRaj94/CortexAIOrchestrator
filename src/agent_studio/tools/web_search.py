import uuid
import httpx
from bs4 import BeautifulSoup
from typing import Type, Dict, Any
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool
from agent_studio.core.hitl import hitl_manager


class WebSearchInput(BaseModel):
    query: str = Field(default="", description="Search query to submit to Bing")


class CustomWebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = (
        "Perform a Google/Bing style query to scrape matching organic search results."
    )
    args_schema: Type[BaseModel] = WebSearchInput

    # Hook for streaming engine to intercept and emit HITL events
    event_callback: Any = None

    def _run(self, query: str) -> str:
        # Sync fallback just uses direct run
        raise NotImplementedError("Use async run (_arun)")

    async def _arun(self, query: str) -> str:
        request_id = f"req_{uuid.uuid4().hex[:8]}"

        # 1. Trigger the callback to emit the hitl_request SSE event to the client
        if self.event_callback:
            await self.event_callback(request_id, self.name, {"query": query})

        # 2. Register and await the HITL approval
        event = hitl_manager.create_request(request_id, self.name, {"query": query})
        await event.wait()

        # 3. Retrieve decision and clean up
        req = hitl_manager.pop_request(request_id)
        if not req or not req["approved"]:
            return "Execution rejected by user approval."

        # 4. Perform Web Search (DuckDuckGo HTML scraping)
        import urllib.parse

        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        encoded_query = urllib.parse.quote(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
        try:
            async with httpx.AsyncClient(
                headers=headers, follow_redirects=True, timeout=15.0
            ) as client:
                res = await client.get(url)
                if res.status_code != 200:
                    return f"Search engine returned HTTP status {res.status_code}"

                soup = BeautifulSoup(res.text, "html.parser")
                results = []
                for item in soup.find_all("div", class_="result"):
                    title_elem = item.find("a", class_="result__a")
                    snippet_elem = item.find(
                        "a", class_="result__snippet"
                    ) or item.find("div", class_="result__snippet")

                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        link = title_elem.get("href", "")
                        snippet = (
                            snippet_elem.get_text(strip=True) if snippet_elem else ""
                        )
                        results.append(
                            f"Title: {title}\nURL: {link}\nAbstract: {snippet}\n"
                        )

                if not results:
                    return "No search results found for the query."

                return "\n---\n".join(results[:5])
        except Exception as e:
            return f"Error occurred during search execution: {str(e)}"
