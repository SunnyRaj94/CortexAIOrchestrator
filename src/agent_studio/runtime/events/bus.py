from typing import Callable, List, Awaitable
from agent_studio.models.events import EventEnvelope
from agent_studio.core.logging import logger

EventHandler = Callable[[EventEnvelope], Awaitable[None]]


class EventBus:
    def __init__(self):
        self._subscribers: List[EventHandler] = []

    def subscribe(self, handler: EventHandler) -> None:
        if handler not in self._subscribers:
            self._subscribers.append(handler)

    async def publish(self, envelope: EventEnvelope) -> None:
        for subscriber in self._subscribers:
            try:
                await subscriber(envelope)
            except Exception as e:
                logger.error(
                    f"[EventBus] Error in subscriber {subscriber}: {e}", exc_info=True
                )
