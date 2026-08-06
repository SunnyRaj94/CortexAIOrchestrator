import yaml
from typing import List, Optional, Any
from pydantic import BaseModel, Field


class ModelConfig(BaseModel):
    provider: str
    model_id: str
    base_url: Optional[str] = None
    api_key_env_var: Optional[str] = "OPENAI_API_KEY"
    temperature: float = 0.1


class EmbeddingConfig(BaseModel):
    provider: str = "sentence_transformers"
    model_name: str = "nomic-ai/nomic-embed-text-v1.5"


class RerankerConfig(BaseModel):
    provider: str = "sentence_transformers"
    model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    top_k: int = 5


class RAGSectionConfig(BaseModel):
    chroma_db_path: str = "data/chroma"
    embeddings: EmbeddingConfig = Field(default_factory=EmbeddingConfig)
    reranker: RerankerConfig = Field(default_factory=RerankerConfig)
    default_indices: List[str] = Field(
        default_factory=lambda: ["financial", "personal"]
    )


class AgentSectionConfig(BaseModel):
    name: str
    description: str
    model: ModelConfig
    rag: RAGSectionConfig
    tools: Any
    system_prompt: str


class RAGAgentConfig(BaseModel):
    agent: AgentSectionConfig


def load_rag_config(config_path: str) -> RAGAgentConfig:
    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return RAGAgentConfig(**data)
