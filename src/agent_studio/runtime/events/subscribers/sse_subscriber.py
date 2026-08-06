import asyncio
import json
from typing import AsyncGenerator, Optional
from agent_studio.models.events import EventEnvelope


class SSESubscriber:
    def __init__(self):
        self.queue: asyncio.Queue[Optional[EventEnvelope]] = asyncio.Queue()

    async def handle_event(self, envelope: EventEnvelope) -> None:
        await self.queue.put(envelope)

    async def close(self) -> None:
        await self.queue.put(None)

    async def get_event_stream(self) -> AsyncGenerator[str, None]:
        while True:
            envelope = await self.queue.get()
            if envelope is None:
                break
            # Using model_dump_json() for proper Pydantic datetime serialization
            json_data = envelope.model_dump_json()
            yield f"data: {json_data}\n\n"
