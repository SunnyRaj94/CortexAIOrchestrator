import json
from pathlib import Path
from typing import Optional, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from agent_studio.core.logging import logger

router = APIRouter()

LOG_FILE_PATH = Path("data/logs/frontend_telemetry.log")


class LogPayload(BaseModel):
    timestamp: str
    level: str
    message: str
    meta: Optional[Any] = None


@router.post("/logs")
async def append_log(payload: LogPayload):
    try:
        LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        meta_str = f" | meta={json.dumps(payload.meta)}" if payload.meta else ""
        log_line = f"[{payload.timestamp}] [{payload.level.upper()}] {payload.message}{meta_str}\n"

        with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
            f.write(log_line)

        logger.debug(f"[POST /logs] {payload.level.upper()}: {payload.message}")

        return {"success": True, "path": str(LOG_FILE_PATH)}
    except Exception as e:
        logger.error(f"[POST /logs] Error writing log: {e}")
        raise HTTPException(status_code=500, detail=str(e))
