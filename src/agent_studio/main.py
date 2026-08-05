from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from agent_studio.core.config import settings
from agent_studio.api.v1.router import api_v1_router
from agent_studio.providers.mcp.mcp_manager import mcp_manager
from agent_studio.core.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    # Safely terminate all spawned MCP subprocesses on exit
    await mcp_manager.shutdown_all()


app = FastAPI(title="Agent Studio Backend API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_all_requests(request: Request, call_next):
    """Log every incoming HTTP request so we can trace what the frontend sends."""
    body_bytes = await request.body()
    body_str = body_bytes.decode("utf-8", errors="replace")[:500] if body_bytes else ""
    logger.info(
        f"[HTTP] {request.method} {request.url.path} | "
        f"query={dict(request.query_params)} | "
        f"body={body_str!r} | "
        f"client={request.client}"
    )
    response = await call_next(request)
    logger.info(f"[HTTP] {request.method} {request.url.path} → {response.status_code}")
    return response


app.include_router(api_v1_router, prefix="/api/v1")
