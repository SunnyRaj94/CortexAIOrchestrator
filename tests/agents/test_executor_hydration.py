import pytest
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.models.events import EventEnvelope

@pytest.mark.asyncio
async def test_executor_hydrates_history(tmp_path: Path):
    db_path = str(tmp_path / "test_exec.db")
    mgr = SQLiteSessionManager(db_path=db_path)
    await mgr.initialize_db()
    
    session_id = "conv_hyd_123"
    await mgr.create_session(session_id, {"agent_name": "GlobalPlannerAgent"})
    
    evt = EventEnvelope(
        event_id="evt_hyd_1",
        session_id=session_id,
        conversation_id=session_id,
        run_id="run_hyd_1",
        event_type="user_message",
        status="completed",
        payload={"role": "user", "content": "Previous message"}
    )
    await mgr.add_event(session_id, evt)
    
    history = await mgr.get_chat_history(session_id)
    assert len(history) == 1
    assert history[0].content == "Previous message"
