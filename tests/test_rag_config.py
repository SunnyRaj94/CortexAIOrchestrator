import os
import pytest
from agent_studio.models.rag_config import RAGAgentConfig, load_rag_config


def test_load_rag_config():
    config = load_rag_config("configs/local/agents/rag_agent.yaml")
    assert config.agent.name == "RagAgent"
    assert config.agent.model.provider == "openai"
    assert config.agent.model.model_id == "gemma-4-e4b"
    assert config.agent.model.base_url == "http://localhost:1234/v1"
    assert config.agent.model.api_key_env_var == "OPENAI_API_KEY"
    assert config.agent.rag.chroma_db_path == "data/chroma"
    assert config.agent.rag.embeddings.model_name == "nomic-ai/nomic-embed-text-v1.5"
    assert (
        config.agent.rag.reranker.model_name == "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )
