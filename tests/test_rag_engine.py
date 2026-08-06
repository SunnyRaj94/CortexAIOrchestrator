import pytest
from pathlib import Path
from agent_studio.tools.rag_engine import RAGEngine


def test_rag_engine_store_and_search(tmp_path):
    chroma_dir = str(tmp_path / "chroma")
    engine = RAGEngine(chroma_db_path=chroma_dir)

    # Create test text file
    doc_path = tmp_path / "salary.txt"
    doc_path.write_text("Annual base salary is $120,000 paid monthly.")

    # Store doc
    count = engine.store_document(file_path=str(doc_path), index_name="financial")
    assert count > 0
    assert "financial" in engine.list_indices()

    # Search doc
    results = engine.search(
        query="What is the salary amount?", index_name="financial", top_k=3, rerank=True
    )
    assert len(results) > 0
    assert "120,000" in results[0]["content"]
    assert results[0]["metadata"]["filename"] == "salary.txt"
