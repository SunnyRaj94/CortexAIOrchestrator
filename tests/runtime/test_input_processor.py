import pytest
from unittest.mock import AsyncMock, MagicMock
from langchain_core.messages import HumanMessage
from agent_studio.runtime.pipeline.input_processor import InputProcessor


@pytest.mark.asyncio
async def test_input_processor_hydration():
    session_manager = MagicMock()
    session_manager.get_chat_history = AsyncMock(
        return_value=[HumanMessage(content="Hello past")]
    )

    processor = InputProcessor(session_manager=session_manager)
    req = await processor.process(
        conversation_id="conv_test_input_proc_unique",
        session_id="ses_test",
        run_id="run_test",
        user_input={"message": "New query", "file_ids": []},
        agent_config={"name": "TestAgent"},
    )

    assert req.query == "New query"
    assert len(req.chat_history) == 1
    assert req.chat_history[0].content == "Hello past"
