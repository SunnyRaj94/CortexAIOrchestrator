from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from agent_studio.providers.mcp.mcp_manager import mcp_manager

router = APIRouter()


class RegisterMCPServerRequest(BaseModel):
    server_name: str
    command: str
    args: List[str]
    env: Optional[Dict[str, str]] = None


@router.get("/mcp/servers")
async def list_mcp_servers():
    return await mcp_manager.list_servers()


@router.post("/mcp/servers", status_code=201)
async def register_mcp_server(request: RegisterMCPServerRequest):
    result = await mcp_manager.start_server(
        server_name=request.server_name,
        command=request.command,
        args=request.args,
        env=request.env,
    )
    if result.get("status") == "failed":
        raise HTTPException(status_code=400, detail=result.get("message"))
    return result
