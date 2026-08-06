import pytest
from pathlib import Path
from agent_studio.tools.rag_parser import parse_document


def test_parse_text_document(tmp_path):
    txt_file = tmp_path / "sample.txt"
    txt_file.write_text(
        "Hello world. This is a sample document for RAG indexing testing."
    )

    docs = parse_document(str(txt_file))
    assert len(docs) > 0
    assert "Hello world" in docs[0].page_content
    assert docs[0].metadata["filename"] == "sample.txt"


def test_parse_markdown_document(tmp_path):
    md_file = tmp_path / "sample.md"
    md_file.write_text(
        "# Financial Report\n\nSalary total is 10000 USD.\n\n## Expenses\n\nRent is 2000 USD."
    )

    docs = parse_document(str(md_file))
    assert len(docs) >= 1
    assert "Salary" in docs[0].page_content or "Financial" in docs[0].page_content
