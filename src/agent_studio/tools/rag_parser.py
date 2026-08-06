import os
import json
from pathlib import Path
from typing import List
from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    MarkdownHeaderTextSplitter,
    RecursiveJsonSplitter,
)


def parse_document(file_path: str) -> List[Document]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = path.suffix.lower()
    filename = path.name

    if ext == ".md":
        content = path.read_text(encoding="utf-8")
        headers_to_split_on = [
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
        ]
        markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=headers_to_split_on
        )
        md_docs = markdown_splitter.split_text(content)
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=150
        )
        docs = text_splitter.split_documents(md_docs)
    elif ext == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        json_splitter = RecursiveJsonSplitter(max_chunk_size=1000)
        docs = json_splitter.create_documents(
            texts=[data] if not isinstance(data, list) else data
        )
    elif ext == ".pdf":
        from langchain_community.document_loaders import PyPDFLoader

        loader = PyPDFLoader(file_path)
        raw_docs = loader.load()
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        docs = splitter.split_documents(raw_docs)
    elif ext == ".csv":
        from langchain_community.document_loaders import CSVLoader

        loader = CSVLoader(file_path)
        docs = loader.load()
    else:
        content = path.read_text(encoding="utf-8", errors="ignore")
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        docs = splitter.create_documents([content])

    for idx, doc in enumerate(docs):
        doc.metadata["filename"] = filename
        doc.metadata["source"] = str(path)
        doc.metadata["chunk_index"] = idx

    return docs
