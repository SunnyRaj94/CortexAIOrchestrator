import pytest
from agent_studio.tools.session_context_qa import SessionContextQATool


@pytest.mark.asyncio
async def test_session_context_qa_tool():
    tool = SessionContextQATool()
    res = await tool.execute(
        inputs={"query": "Summarize candidate profile"},
        context={"conversation_id": "test_conv"},
    )
    assert res["status"] == "success"
    assert res["query"] == "Summarize candidate profile"
