import aiosqlite
import json
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.core.config import settings

router = APIRouter()
session_manager = SQLiteSessionManager()


class CreateConversationRequest(BaseModel):
    conversation_id: str
    agent_name: str
    metadata: Optional[Dict[str, Any]] = None


@router.get("/conversations")
async def list_conversations() -> List[Dict[str, Any]]:
    # Query distinct conversations / sessions from DB
    await session_manager.initialize_db()
    results = []
    async with aiosqlite.connect(settings.SQLITE_DB_PATH) as db:
        async with db.execute(
            "SELECT session_id, metadata, user_payload, created_at, status FROM sessions"
        ) as cursor:
            async for row in cursor:
                metadata = json.loads(row[1]) if row[1] else {}
                user_payload = json.loads(row[2]) if row[2] else None
                created_at = row[3] or "2026-08-05T08:00:00Z"
                status = row[4] or "active"
                agent_name = metadata.get("agent_name", "ResearchAgent")
                title = metadata.get(
                    "title",
                    f"Conversation {row[0][:8] if len(row[0]) > 8 else row[0]}",
                )
                results.append(
                    {
                        "id": row[0],
                        "conversation_id": row[0],
                        "session_id": row[0],
                        "title": title,
                        "agent_name": agent_name,
                        "created_at": created_at,
                        "status": status,
                        "metadata": metadata,
                        "user_payload": user_payload,
                    }
                )
    return results


@router.get("/conversations/user/{user_id}")
async def list_conversations_by_user(
    user_id: str, tenant_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    results = await session_manager.get_sessions_by_user(
        user_id=user_id, tenant_id=tenant_id
    )
    return results


from agent_studio.core.logging import logger


@router.post("/conversations", status_code=201)
async def create_conversation(request_data: Dict[str, Any]):
    logger.info(
        f"Create conversation request received for conversation ID: {request_data.get('conversation_id') or request_data.get('session_id')}"
    )

    # Extract keys loosely, defaulting to random UUIDs if missing
    import uuid

    conversation_id = (
        request_data.get("conversation_id")
        or request_data.get("session_id")
        or f"conv_{uuid.uuid4().hex[:8]}"
    )
    agent_name = request_data.get("agent_name") or "ResearchAgent"
    title = request_data.get("title") or "New Conversation"
    metadata = request_data.get("metadata") or {}
    metadata["agent_name"] = agent_name
    metadata["title"] = title
    user_payload = request_data.get("user_payload") or {}

    # Validate user_id if provided
    if user_payload.get("user_id"):
        user = await session_manager.get_user(user_payload["user_id"])
        if not user:
            raise HTTPException(
                status_code=404,
                detail=f"User '{user_payload['user_id']}' not found. Register the user first via POST /api/v1/users",
            )
        if not user.get("is_active"):
            raise HTTPException(
                status_code=404,
                detail=f"User '{user_payload['user_id']}' has been deactivated",
            )

    await session_manager.create_session(
        conversation_id, metadata, user_payload=user_payload
    )
    return {
        "id": conversation_id,
        "conversation_id": conversation_id,
        "session_id": conversation_id,
        "title": request_data.get("title", "New Conversation"),
        "agent_name": agent_name,
        "user_payload": user_payload,
        "status": "created",
    }


@router.get("/conversations/{session_id}/events")
async def get_conversation_events(session_id: str) -> List[Dict[str, Any]]:
    events = await session_manager.get_events(session_id)
    return events


@router.delete("/conversations/{session_id}", status_code=200)
async def delete_conversation(session_id: str):
    await session_manager.initialize_db()
    async with aiosqlite.connect(settings.SQLITE_DB_PATH) as db:
        # Delete from sessions table
        await db.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
        # Delete all events associated with this session/conversation
        await db.execute("DELETE FROM events WHERE session_id = ?", (session_id,))
        await db.commit()
    return {
        "status": "deleted",
        "conversation_id": session_id,
        "message": f"Conversation session {session_id} and all its event logs deleted successfully.",
    }
