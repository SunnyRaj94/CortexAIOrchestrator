from fastapi import APIRouter
from typing import List, Dict, Any
from agent_studio.tools.web_search import CustomWebSearchTool

router = APIRouter()


@router.get("/tools")
async def list_tools() -> List[Dict[str, Any]]:
    # Introspect custom and builtin tools in the registry
    search_tool = CustomWebSearchTool()
    args_schema = {}
    if hasattr(search_tool, "args_schema") and search_tool.args_schema:
        args_schema = search_tool.args_schema.model_json_schema()
    elif hasattr(search_tool, "input_schema"):
        args_schema = search_tool.input_schema

    return [
        {
            "name": getattr(
                search_tool, "id", getattr(search_tool, "name", "web_search")
            ),
            "description": getattr(search_tool, "description", ""),
            "args_schema": args_schema,
        }
    ]
