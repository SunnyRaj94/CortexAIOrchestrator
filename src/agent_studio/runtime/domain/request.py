from dataclasses import dataclass, field
from typing import List, Dict, Any
from langchain_core.messages import BaseMessage


@dataclass
class AttachmentContext:
    file_id: str
    path: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionRequest:
    conversation_id: str
    session_id: str
    run_id: str
    query: str
    attachments: List[AttachmentContext] = field(default_factory=list)
    chat_history: List[BaseMessage] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
