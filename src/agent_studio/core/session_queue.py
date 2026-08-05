import asyncio
from typing import Dict
from agent_studio.core.logging import logger


class SessionQueueManager:
    def __init__(self):
        # Maps conversation_id -> asyncio.Queue of user messages (str)
        self._queues: Dict[str, asyncio.Queue] = {}

    def get_queue(self, conversation_id: str) -> asyncio.Queue:
        if conversation_id not in self._queues:
            self._queues[conversation_id] = asyncio.Queue()
            logger.debug(
                f"[SessionQueueManager] Created NEW queue for conversation_id={conversation_id!r} | "
                f"total active queues: {list(self._queues.keys())}"
            )
        else:
            logger.debug(
                f"[SessionQueueManager] Reusing existing queue for conversation_id={conversation_id!r} | "
                f"current queue size: {self._queues[conversation_id].qsize()}"
            )
        return self._queues[conversation_id]

    def remove_queue(self, conversation_id: str):
        if conversation_id in self._queues:
            del self._queues[conversation_id]
            logger.debug(
                f"[SessionQueueManager] Removed queue for conversation_id={conversation_id!r} | "
                f"remaining queues: {list(self._queues.keys())}"
            )

    def active_queue_ids(self):
        return list(self._queues.keys())


session_queue_manager = SessionQueueManager()
