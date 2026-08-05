import os
from fastapi import APIRouter
from agent_studio.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "environment": settings.APP_ENV,
        "database_path": settings.SQLITE_DB_PATH,
        "pid": os.getpid(),
    }
