import pytest
from pathlib import Path
from agent_studio.tools.document_reader import DocumentReaderTool

@pytest.mark.asyncio
async def test_document_reader_tool(tmp_path: Path):
    conv_id = "test_conv_doc"
    session_dir = tmp_path / "sessions" / conv_id / "files"
    session_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = session_dir / "sample.txt"
    file_path.write_text("Candidate skills: Python, PyTorch, SQL, FastAPI.")
    
    tool = DocumentReaderTool(data_dir=tmp_path / "sessions")
    res = await tool.execute(
        inputs={"query": "What are the candidate skills?", "file_name": "sample.txt"},
        context={"conversation_id": conv_id}
    )
    assert res["status"] == "success"
    assert "Python" in res["content"]
