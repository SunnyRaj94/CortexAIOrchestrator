from fastapi import APIRouter
from agent_studio.api.v1.chat import router as chat_router
from agent_studio.api.v1.hitl import router as hitl_router
from agent_studio.api.v1.health import router as health_router
from agent_studio.api.v1.conversations import router as conversations_router
from agent_studio.api.v1.agents import router as agents_router
from agent_studio.api.v1.tools import router as tools_router
from agent_studio.api.v1.mcp import router as mcp_router
from agent_studio.api.v1.users import router as users_router
from agent_studio.api.v1.files import router as files_router
from agent_studio.api.v1.logs import router as logs_router

api_v1_router = APIRouter()
api_v1_router.include_router(chat_router)
api_v1_router.include_router(hitl_router)
api_v1_router.include_router(health_router)
api_v1_router.include_router(users_router)
api_v1_router.include_router(conversations_router)
api_v1_router.include_router(agents_router)
api_v1_router.include_router(tools_router)
api_v1_router.include_router(mcp_router)
api_v1_router.include_router(files_router)
api_v1_router.include_router(logs_router)
