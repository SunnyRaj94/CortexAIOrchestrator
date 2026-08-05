from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class UserPayload(BaseModel):
    user_id: Optional[str] = None
    user_name: Optional[str] = None
    tenant_id: Optional[str] = None
    org_id: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    extra: Optional[Dict[str, Any]] = None


class User(BaseModel):
    user_id: str
    user_name: str
    email: Optional[str] = None
    tenant_id: Optional[str] = None
    org_id: Optional[str] = None
    role: str = "user"
    extra: Optional[Dict[str, Any]] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatSession(BaseModel):
    session_id: str
    conversation_id: str
    agent_name: str
    user_payload: Optional[UserPayload] = None
    metadata: Optional[Dict[str, Any]] = None
