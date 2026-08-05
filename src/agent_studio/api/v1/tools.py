from fastapi import APIRouter
from typing import List, Dict, Any
from agent_studio.tools.web_search import CustomWebSearchTool

router = APIRouter()


@router.get("/tools")
async def list_tools() -> List[Dict[str, Any]]:
    # Introspect custom and builtin tools in the registry
    search_tool = CustomWebSearchTool()
    return [
        {
            "name": search_tool.name,
            "description": search_tool.description,
            "args_schema": (
                search_tool.args_schema.model_json_schema()
                if search_tool.args_schema
                else {}
            ),
        }
    ]
