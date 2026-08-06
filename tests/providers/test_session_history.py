import pytest
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.models.events import EventEnvelope

@pytest.mark.asyncio
async def test_get_chat_history(tmp_path: Path):
    db_path = str(tmp_path / "test_session.db")
    mgr = SQLiteSessionManager(db_path=db_path)
    await mgr.initialize_db()
    
    session_id = "conv_test_123"
    await mgr.create_session(session_id, {"agent_name": "TestAgent"})
    
    evt1 = EventEnvelope(
        event_id="evt_1",
        session_id=session_id,
        conversation_id=session_id,
        run_id="run_1",
        event_type="user_message",
        status="completed",
        payload={"role": "user", "content": "What is the weather?"}
    )
    await mgr.add_event(session_id, evt1)
    
    evt2 = EventEnvelope(
        event_id="evt_2",
        session_id=session_id,
        conversation_id=session_id,
        run_id="run_1",
        event_type="agent_finished",
        status="completed",
        payload={"response": "It is sunny today."}
    )
    await mgr.add_event(session_id, evt2)
    
    history = await mgr.get_chat_history(session_id)
    assert len(history) == 2
    assert isinstance(history[0], HumanMessage)
    assert history[0].content == "What is the weather?"
    assert isinstance(history[1], AIMessage)
    assert history[1].content == "It is sunny today."
