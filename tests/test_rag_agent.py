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
