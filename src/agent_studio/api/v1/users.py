from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.core.logging import logger

router = APIRouter()
session_manager = SQLiteSessionManager()


class CreateUserRequest(BaseModel):
    user_name: str
    email: Optional[str] = None
    tenant_id: Optional[str] = None
    org_id: Optional[str] = None
    role: str = "user"
    extra: Optional[Dict[str, Any]] = None


class UpdateUserRequest(BaseModel):
    user_name: Optional[str] = None
    email: Optional[str] = None
    tenant_id: Optional[str] = None
    org_id: Optional[str] = None
    role: Optional[str] = None
    extra: Optional[Dict[str, Any]] = None


@router.post("/users", status_code=201)
async def create_user(request: CreateUserRequest):
    """Register a new user. user_id is auto-generated."""
    logger.info(
        f"Creating user: user_name={request.user_name!r}, email={request.email!r}, tenant_id={request.tenant_id!r}"
    )
    try:
        user = await session_manager.create_user(
            user_name=request.user_name,
            email=request.email,
            tenant_id=request.tenant_id,
            org_id=request.org_id,
            role=request.role,
            extra=request.extra,
        )
        logger.info(f"User created successfully: user_id={user['user_id']}")
        return user
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/users")
async def list_users(
    tenant_id: Optional[str] = None, include_inactive: bool = False
) -> List[Dict[str, Any]]:
    """List all users. Optionally filter by tenant_id."""
    users = await session_manager.list_users(
        tenant_id=tenant_id, include_inactive=include_inactive
    )
    return users


@router.get("/users/{user_id}")
async def get_user(user_id: str):
    """Get a single user by user_id."""
    user = await session_manager.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"User '{user_id}' not found")
    return user


@router.put("/users/{user_id}")
async def update_user(user_id: str, request: UpdateUserRequest):
    """Update user fields. Only provided fields are updated."""
    existing = await session_manager.get_user(user_id)
    if not existing:
        raise HTTPException(status_code=404, detail=f"User '{user_id}' not found")
    if not existing.get("is_active"):
        raise HTTPException(
            status_code=404, detail=f"User '{user_id}' has been deactivated"
        )

    updates = request.model_dump(exclude_none=True)
    logger.info(f"Updating user {user_id}: {updates}")
    updated = await session_manager.update_user(user_id, updates)
    return updated


@router.delete("/users/{user_id}")
async def delete_user(user_id: str):
    """Soft-delete a user (sets is_active=False)."""
    deleted = await session_manager.delete_user(user_id)
    if not deleted:
        raise HTTPException(
            status_code=404, detail=f"User '{user_id}' not found or already deactivated"
        )
    return {
        "status": "deleted",
        "user_id": user_id,
        "message": f"User {user_id} has been deactivated",
    }
