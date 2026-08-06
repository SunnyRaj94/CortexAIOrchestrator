from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class SessionManagerInterface(ABC):
    @abstractmethod
    async def create_session(
        self,
        session_id: str,
        metadata: Dict[str, Any],
        user_payload: Dict[str, Any] = None,
    ) -> None:
        """Initialize a new conversation execution session."""
        pass

    @abstractmethod
    async def add_event(
        self, session_id: str, event: BaseModel, user_payload: Dict[str, Any] = None
    ) -> None:
        """Persist an envelope payload event to execution logs."""
        pass

    @abstractmethod
    async def get_events(self, session_id: str) -> List[Dict[str, Any]]:
        """Retrieve all execution log events under the session ID context."""
        pass

    @abstractmethod
    async def get_chat_history(self, session_id: str) -> List[Any]:
        """Retrieve past LLM chat history messages under the session ID context."""
        pass
