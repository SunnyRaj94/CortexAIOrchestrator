from typing import Optional
from agent_studio.models.events import EventEnvelope
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.core.logging import logger


class SQLiteSubscriber:
    def __init__(self, session_manager: Optional[SQLiteSessionManager] = None):
        self.session_manager = session_manager or SQLiteSessionManager()

    async def handle_event(self, envelope: EventEnvelope) -> None:
        try:
            await self.session_manager.add_event(envelope.session_id, envelope)
        except Exception as e:
            logger.error(
                f"[SQLiteSubscriber] Failed to persist event {envelope.event_type}: {e}"
            )
