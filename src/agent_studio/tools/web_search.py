import urllib.parse
import httpx
from bs4 import BeautifulSoup
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType


class WebSearchTool(Capability):
    id: str = "web_search"
    name: str = "Web Search Tool"
    type: CapabilityType = CapabilityType.TOOL
    description: str = (
        "Perform DuckDuckGo/Bing web queries to fetch matching organic search results."
    )
    input_schema: Dict[str, Any] = {"query": "Search query string (required)"}
    requires_hitl: bool = True

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        query = inputs.get("query", "")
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
                    return {
                        "status": "error",
                        "error": f"Search engine returned HTTP status {res.status_code}",
                    }

                soup = BeautifulSoup(res.text, "html.parser")
                results = []
                for result in soup.find_all("div", class_="result"):
                    title_elem = result.find("a", class_="result__a")
                    snippet_elem = result.find("a", class_="result__snippet")
                    if title_elem:
                        results.append(
                            {
                                "title": title_elem.get_text(strip=True),
                                "link": title_elem.get("href", ""),
                                "snippet": (
                                    snippet_elem.get_text(strip=True)
                                    if snippet_elem
                                    else ""
                                ),
                            }
                        )
                return {"status": "success", "query": query, "results": results[:5]}
        except Exception as e:
            return {"status": "error", "error": str(e)}


# Backward compatibility alias
CustomWebSearchTool = WebSearchTool
