from datetime import datetime
from typing import Dict, Any
from pydantic import BaseModel, Field


class EventEnvelope(BaseModel):
    event_id: str
    session_id: str
    conversation_id: str
    run_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    event_type: str
    status: str
    payload: Dict[str, Any]
