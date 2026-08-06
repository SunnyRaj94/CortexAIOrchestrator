import pytest
from agent_studio.agents.rag.agent import RagAgent


def test_rag_agent_intent_parsing(tmp_path):
    agent = RagAgent(
        config_path="configs/local/agents/rag_agent.yaml",
        chroma_dir=str(tmp_path / "chroma"),
    )

    # Test slash command parsing
    res = agent.process_query("/my-rag-agent list indices")
    assert "indices" in res.lower() or "collections" in res.lower()


def test_rag_agent_session_attachment_indexing(tmp_path):
    agent = RagAgent(
        config_path="configs/local/agents/rag_agent.yaml",
        chroma_dir=str(tmp_path / "chroma"),
    )

    # Create dummy uploaded file in session directory
    sess_dir = tmp_path / "data" / "sessions" / "conv_test_attachment" / "files"
    sess_dir.mkdir(parents=True, exist_ok=True)
    test_file = sess_dir / "file_1234_rec.txt"
    test_file.write_text(
        "Juicy chicken pakora recipe with gram flour batter and spices."
    )

    import os

    orig_cwd = os.getcwd()
    try:
        os.chdir(tmp_path)
        res = agent.process_query(
            "/agents rag_agent please add this doc also in index .. in normal index \n\n[Attached: rec.txt]"
        )
        assert "Successfully indexed" in res
        assert "rec.txt" in res
    finally:
        os.chdir(orig_cwd)
