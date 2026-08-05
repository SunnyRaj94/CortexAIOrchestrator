import os
import pytest
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.models.events import EventEnvelope


@pytest.mark.asyncio
async def test_sqlite_session_flow():
    db_file = "test_studio.db"
    if os.path.exists(db_file):
        os.remove(db_file)

    mgr = SQLiteSessionManager(db_path=db_file)
    await mgr.create_session("sess_1", {"agent": "Test"})

    evt = EventEnvelope(
        event_id="evt_1",
        session_id="sess_1",
        conversation_id="conv_1",
        run_id="run_1",
        event_type="test_event",
        status="completed",
        payload={"msg": "hello"},
    )
    await mgr.add_event("sess_1", evt)
    logs = await mgr.get_events("sess_1")
    assert len(logs) == 1
    assert logs[0]["event_id"] == "evt_1"

    # Cleanup after test
    if os.path.exists(db_file):
        os.remove(db_file)


@pytest.mark.asyncio
async def test_sqlite_session_update_event():
    db_file = "test_studio_update.db"
    if os.path.exists(db_file):
        os.remove(db_file)

    mgr = SQLiteSessionManager(db_path=db_file)
    await mgr.create_session("sess_1", {"agent": "Test"})

    evt_1 = EventEnvelope(
        event_id="evt_resp_1",
        session_id="sess_1",
        conversation_id="conv_1",
        run_id="run_1",
        event_type="agent_response",
        status="running",
        payload={"content": "Hello"},
    )
    await mgr.add_event("sess_1", evt_1)

    evt_2 = EventEnvelope(
        event_id="evt_resp_1",
        session_id="sess_1",
        conversation_id="conv_1",
        run_id="run_1",
        event_type="agent_response",
        status="completed",
        payload={"content": "Hello world!"},
    )
    await mgr.add_event("sess_1", evt_2)

    logs = await mgr.get_events("sess_1")
    assert len(logs) == 1
    assert logs[0]["event_id"] == "evt_resp_1"
    assert logs[0]["status"] == "completed"
    assert logs[0]["payload"]["content"] == "Hello world!"

    if os.path.exists(db_file):
        os.remove(db_file)

