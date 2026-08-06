import pytest
import asyncio
import json
import uuid
from agent_studio.models.events import EventEnvelope
from agent_studio.runtime.events.bus import EventBus
from agent_studio.runtime.events.subscribers.sse_subscriber import SSESubscriber

@pytest.mark.asyncio
async def test_event_bus_and_sse_subscriber():
    bus = EventBus()
    sse_sub = SSESubscriber()
    bus.subscribe(sse_sub.handle_event)

    envelope = EventEnvelope(
        event_id=f"evt_{uuid.uuid4().hex[:8]}",
        event_type="agent_started",
        session_id="ses_1",
        conversation_id="conv_1",
        run_id="run_1",
        status="running",
        payload={"agent_name": "Test"}
    )

    await bus.publish(envelope)
    
    # Read stream queue
    item = await asyncio.wait_for(sse_sub.get_event_stream().__anext__(), timeout=1.0)
    assert item.startswith("data: ")
    data_json = json.loads(item[6:].strip())
    assert data_json["event_type"] == "agent_started"
