# RagAgent Specification & Guide

`RagAgent` is a specialized agent for document storage, multi-index vector database management, multi-format document parsing, semantic search, local re-ranking, and human-in-the-loop (HITL) CRUD operations.

---

## 🌟 Key Features

* **Persistent Vector Storage**: Uses ChromaDB stored at `data/chroma`.
* **Multi-Index Support**: Creates and manages separate collections (e.g. `financial`, `personal`, `work`). If no index is specified during search, queries all available indices and aggregates results.
* **Local Embeddings**: `SentenceTransformers` (`nomic-ai/nomic-embed-text-v1.5`) loaded with singleton memory caching.
* **Local Re-ranking**: `SentenceTransformers` (`cross-encoder/ms-marco-MiniLM-L-6-v2`) re-ranks candidate matches before returning results.
* **Multi-Format Parsing**: Auto-detects parser strategy by extension (`.pdf`, `.md`, `.csv`, `.json`, `.txt`).
* **Human-In-The-Loop (HITL)**: Requires explicit confirmation before updating or deleting existing documents.
* **RAG MCP Server**: Underlying capabilities are exposed as MCP tools (`rag_store_doc`, `rag_search`, `rag_similar_docs`, `rag_delete_doc`, `rag_list_indices`).

---

## ⚙️ Configuration (`configs/local/agents/rag_agent.yaml`)

```yaml
agent:
  name: "RagAgent"
  description: "Specialized document storage, indexing, multi-index retrieval, re-ranking, and CRUD lifecycle agent."
  
  model:
    provider: "openai"
    model_id: "gemma-4-e4b"
    base_url: "http://localhost:1234/v1"
    api_key_env_var: "OPENAI_API_KEY"
    temperature: 0.1

  rag:
    chroma_db_path: "data/chroma"
    embeddings:
      provider: "sentence_transformers"
      model_name: "nomic-ai/nomic-embed-text-v1.5"
    reranker:
      provider: "sentence_transformers"
      model_name: "cross-encoder/ms-marco-MiniLM-L-6-v2"
      top_k: 5
    default_indices:
      - "financial"
      - "personal"

  tools:
    builtins:
      - "rag_store_doc"
      - "rag_search"
      - "rag_similar_docs"
      - "rag_update_doc"
      - "rag_delete_doc"
      - "rag_list_indices"
```

---

## 💡 Usage Examples

### 1. Upload & Index Document
* **Command**: `/agent rag_agent upload path/to/tax_2024.pdf into financial index`
* **Behavior**: Parses PDF, extracts text chunks, embeds using `nomic-embed-text`, and stores in collection `financial`.

### 2. Search Documents (Multi-Index Fallback)
* **Command**: `/agent rag_agent find salary documents`
* **Behavior**: Queries all active collections in ChromaDB, re-ranks top candidates using `CrossEncoder`, and returns matching citations.

### 3. List Active Indices
* **Command**: `/agent rag_agent list indices`
* **Behavior**: Returns all active collection names in ChromaDB.

### 4. Delete Document (Interactive HITL)
* **Command**: `/agent rag_agent delete tax_2024.pdf from financial index`
* **Behavior**: Prompts user for confirmation (`CONFIRM_REQUIRED`) before deleting chunks from ChromaDB.
