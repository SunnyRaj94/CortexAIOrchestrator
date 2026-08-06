import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from sentence_transformers import SentenceTransformer, CrossEncoder
from agent_studio.tools.rag_parser import parse_document

MODEL_CACHE_DIR = "data/models/huggingface"
os.makedirs(MODEL_CACHE_DIR, exist_ok=True)
os.environ["HF_HOME"] = MODEL_CACHE_DIR
os.environ["TRANSFORMERS_CACHE"] = MODEL_CACHE_DIR

_MODEL_CACHE: Dict[str, Any] = {}


def get_cached_sentence_transformer(model_name: str) -> SentenceTransformer:
    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = SentenceTransformer(
            model_name, trust_remote_code=True, cache_folder=MODEL_CACHE_DIR
        )
    return _MODEL_CACHE[model_name]


def get_cached_cross_encoder(model_name: str) -> CrossEncoder:
    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = CrossEncoder(model_name, max_length=512)
    return _MODEL_CACHE[model_name]


class RAGEngine:
    def __init__(
        self,
        chroma_db_path: str = "data/chroma",
        embedding_model_name: str = "nomic-ai/nomic-embed-text-v1.5",
        reranker_model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    ):
        os.makedirs(chroma_db_path, exist_ok=True)
        self.chroma_db_path = chroma_db_path
        self.embedding_model_name = embedding_model_name
        self.reranker_model_name = reranker_model_name
        self._client = None
        self._embedding_model = None
        self._reranker = None

    @property
    def client(self):
        if not self._client:
            self._client = chromadb.PersistentClient(path=self.chroma_db_path)
        return self._client

    @property
    def chroma_client(self):
        return self.client

    @property
    def embedding_model(self) -> SentenceTransformer:
        if not self._embedding_model:
            self._embedding_model = get_cached_sentence_transformer(
                self.embedding_model_name
            )
        return self._embedding_model

    @property
    def reranker(self) -> CrossEncoder:
        if not self._reranker:
            self._reranker = get_cached_cross_encoder(self.reranker_model_name)
        return self._reranker

    def _get_collection(self, index_name: str):
        return self.client.get_or_create_collection(name=index_name)

    def list_indices(self) -> List[str]:
        cols = self.client.list_collections()
        return [c.name for c in cols]

    def store_document(self, file_path: str, index_name: str) -> int:
        docs = parse_document(file_path)
        collection = self._get_collection(index_name)

        texts = [d.page_content for d in docs]
        embeddings = self.embedding_model.encode(texts).tolist()

        ids = [
            f"{Path(file_path).name}_chunk_{d.metadata['chunk_index']}" for d in docs
        ]
        metadatas = [d.metadata for d in docs]

        collection.upsert(
            ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas
        )
        return len(docs)

    def search(
        self,
        query: str,
        index_name: Optional[str] = None,
        top_k: int = 5,
        rerank: bool = True,
    ) -> List[Dict[str, Any]]:
        indices = [index_name] if index_name else self.list_indices()
        if not indices:
            return []

        query_emb = self.embedding_model.encode([query]).tolist()
        candidates = []

        for idx in indices:
            col = self._get_collection(idx)
            cnt = col.count()
            if cnt == 0:
                continue
            res = col.query(query_embeddings=query_emb, n_results=min(10, cnt))
            if res and res["documents"] and res["documents"][0]:
                for doc_text, meta, doc_id in zip(
                    res["documents"][0], res["metadatas"][0], res["ids"][0]
                ):
                    candidates.append(
                        {
                            "id": doc_id,
                            "content": doc_text,
                            "metadata": meta,
                            "index_name": idx,
                        }
                    )

        if not candidates:
            return []

        if rerank and len(candidates) > 1:
            pairs = [[query, c["content"]] for c in candidates]
            scores = self.reranker.predict(pairs)
            for idx_c, score in enumerate(scores):
                candidates[idx_c]["rerank_score"] = float(score)
            candidates.sort(key=lambda x: x["rerank_score"], reverse=True)

        return candidates[:top_k]

    def find_similar_docs(
        self, doc_name_or_content: str, index_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        results = self.search(
            query=doc_name_or_content, index_name=index_name, top_k=5, rerank=False
        )
        matched_docs = {}
        for r in results:
            fname = r["metadata"].get("filename", "")
            if fname not in matched_docs:
                matched_docs[fname] = {
                    "filename": fname,
                    "index_name": r["index_name"],
                    "chunk_sample": r["content"][:100],
                }
        return list(matched_docs.values())

    def delete_document(self, doc_name: str, index_name: str) -> int:
        col = self._get_collection(index_name)
        res = col.get(where={"filename": doc_name})
        if res and res["ids"]:
            col.delete(ids=res["ids"])
            return len(res["ids"])
        return 0
