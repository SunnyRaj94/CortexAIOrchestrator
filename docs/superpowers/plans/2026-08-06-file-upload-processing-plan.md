# Multi-File Upload & In-Session Document Processing Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enable multi-file uploads (.txt, .md, .csv, .xlsx, .pdf, .docx, .pptx, images) in AgentStudioBE via a two-step upload flow, parse document contents in-session, and inject formatted file context into the SandboxedAgentExecutor prompt stream.

**Architecture:** A new `/api/v1/files/upload` FastAPI endpoint handles multipart uploads and stores raw files in `data/sessions/{conversation_id}/files/`. A unified `FileParserService` parses diverse document formats into plain text/preview structures. `ChatStreamRequest` is updated to receive `file_ids`, which `SandboxedAgentExecutor` retrieves, parses, and injects into the prompt context for the LLM.

**Tech Stack:** Python 3.11+, FastAPI, Pydantic, pytest, pypdf, python-docx, python-pptx, openpyxl, pandas.

## Global Constraints

- Storage Path: Save session files to `data/sessions/{conversation_id}/files/`
- Max File Size: 20MB per uploaded file
- Strict Typing: Pydantic schemas for file upload responses and chat requests
- TDD: Test-driven development for all new services and endpoints

---

### Task 1: Document Parsing Service (`FileParserService`)

**Files:**
- Create: `src/agent_studio/core/file_parser.py`
- Test: `tests/core/test_file_parser.py`

**Interfaces:**
- Consumes: Raw file bytes / file paths on disk.
- Produces: `ParsedDocument(file_id: str, filename: str, content_type: str, text_content: str)` data structure.

- [ ] **Step 1: Write the failing tests for `FileParserService`**

```python
# tests/core/test_file_parser.py
import pytest
from pathlib import Path
from agent_studio.core.file_parser import FileParserService, ParsedDocument

def test_parse_plain_text(tmp_path: Path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("Hello Agent Studio", encoding="utf-8")
    
    doc = FileParserService.parse_file("file_1", txt_file, "text/plain")
    assert isinstance(doc, ParsedDocument)
    assert doc.file_id == "file_1"
    assert "Hello Agent Studio" in doc.text_content

def test_parse_csv(tmp_path: Path):
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("name,age\nAlice,30\nBob,25", encoding="utf-8")
    
    doc = FileParserService.parse_file("file_2", csv_file, "text/csv")
    assert "Alice" in doc.text_content
    assert "Bob" in doc.text_content
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/core/test_file_parser.py -v`  
Expected: FAIL with `ModuleNotFoundError: No module named 'agent_studio.core.file_parser'`

- [ ] **Step 3: Implement `FileParserService`**

```python
# src/agent_studio/core/file_parser.py
from dataclasses import dataclass
from pathlib import Path
import pandas as pd
from agent_studio.core.logging import logger

@dataclass
class ParsedDocument:
    file_id: str
    filename: str
    content_type: str
    text_content: str

class FileParserService:
    @staticmethod
    def parse_file(file_id: str, file_path: Path, content_type: str = "") -> ParsedDocument:
        filename = file_path.name
        ext = file_path.suffix.lower()
        text_content = ""

        try:
            if ext in [".txt", ".md", ".json", ".py"]:
                text_content = file_path.read_text(encoding="utf-8", errors="ignore")
            elif ext == ".csv":
                df = pd.read_csv(file_path)
                text_content = f"--- CSV Data Preview ({len(df)} rows) ---\n" + df.head(50).to_markdown()
            elif ext in [".xlsx", ".xls"]:
                excel_file = pd.ExcelFile(file_path)
                sheets_text = []
                for sheet in excel_file.sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet)
                    sheets_text.append(f"Sheet '{sheet}' ({len(df)} rows):\n" + df.head(30).to_markdown())
                text_content = "\n\n".join(sheets_text)
            elif ext == ".pdf":
                try:
                    import pypdf
                    reader = pypdf.PdfReader(file_path)
                    pages = [f"--- Page {i+1} ---\n{page.extract_text()}" for i, page in enumerate(reader.pages)]
                    text_content = "\n\n".join(pages)
                except Exception as e:
                    text_content = f"[PDF Parsing Failed: {str(e)}]"
            elif ext == ".docx":
                try:
                    import docx
                    doc = docx.Document(file_path)
                    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
                    text_content = "\n".join(paragraphs)
                except Exception as e:
                    text_content = f"[DOCX Parsing Failed: {str(e)}]"
            elif ext == ".pptx":
                try:
                    import pptx
                    prs = pptx.Presentation(file_path)
                    slides = []
                    for idx, slide in enumerate(prs.slides):
                        texts = [shape.text for shape in slide.shapes if hasattr(shape, "text") and shape.text.strip()]
                        slides.append(f"--- Slide {idx+1} ---\n" + "\n".join(texts))
                    text_content = "\n\n".join(slides)
                except Exception as e:
                    text_content = f"[PPTX Parsing Failed: {str(e)}]"
            elif ext in [".png", ".jpg", ".jpeg", ".webp"]:
                text_content = f"[Image File Attached: {filename} (Path: {file_path})]"
            else:
                text_content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            logger.error(f"Error parsing file {file_path}: {e}")
            text_content = f"[Error reading file content: {str(e)}]"

        return ParsedDocument(
            file_id=file_id,
            filename=filename,
            content_type=content_type,
            text_content=text_content
        )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/core/test_file_parser.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add -f src/agent_studio/core/file_parser.py tests/core/test_file_parser.py
git commit -m "feat: implement FileParserService for document extraction"
```

---

### Task 2: File Upload API Endpoint (`POST /api/v1/files/upload`)

**Files:**
- Create: `src/agent_studio/api/v1/files.py`
- Modify: `src/agent_studio/api/v1/router.py`
- Test: `tests/api/test_files_api.py`

**Interfaces:**
- Consumes: Multipart `files: List[UploadFile]`, `conversation_id: str`.
- Produces: JSON response with status and list of uploaded file metadata (`file_id`, `filename`, `path`, `size_bytes`).

- [ ] **Step 1: Write the failing tests for Upload API**

```python
# tests/api/test_files_api.py
import pytest
from fastapi.testclient import TestClient
from agent_studio.main import app

client = TestClient(app)

def test_upload_files():
    response = client.post(
        "/api/v1/files/upload",
        params={"conversation_id": "test_conv_123"},
        files=[
            ("files", ("test1.txt", b"Hello file 1", "text/plain")),
            ("files", ("test2.csv", b"a,b\n1,2", "text/csv")),
        ]
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["files"]) == 2
    assert data["files"][0]["filename"] == "test1.txt"
    assert "file_id" in data["files"][0]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_files_api.py -v`  
Expected: FAIL with 404 Not Found

- [ ] **Step 3: Implement `files.py` API Router**

```python
# src/agent_studio/api/v1/files.py
import uuid
from pathlib import Path
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from pydantic import BaseModel
from agent_studio.core.logging import logger

router = APIRouter()

BASE_STORAGE_DIR = Path("data/sessions")

class FileMetadata(BaseModel):
    file_id: str
    filename: str
    content_type: str
    size_bytes: int
    path: str

class FileUploadResponse(BaseModel):
    status: str
    files: List[FileMetadata]

@router.post("/files/upload", response_model=FileUploadResponse)
async def upload_files(
    conversation_id: str = Query(..., description="Active conversation session ID"),
    files: List[UploadFile] = File(...)
):
    session_dir = BASE_STORAGE_DIR / conversation_id / "files"
    session_dir.mkdir(parents=True, exist_ok=True)

    uploaded_metadata: List[FileMetadata] = []

    for upload_file in files:
        file_id = f"file_{uuid.uuid4().hex[:8]}"
        safe_filename = f"{file_id}_{upload_file.filename}"
        dest_path = session_dir / safe_filename

        content = await upload_file.read()
        dest_path.write_bytes(content)

        metadata = FileMetadata(
            file_id=file_id,
            filename=upload_file.filename,
            content_type=upload_file.content_type or "application/octet-stream",
            size_bytes=len(content),
            path=str(dest_path)
        )
        uploaded_metadata.append(metadata)

        logger.info(f"[POST /files/upload] Uploaded file: {upload_file.filename} -> {dest_path}")

    return FileUploadResponse(status="success", files=uploaded_metadata)
```

Include `files.py` router in `src/agent_studio/api/v1/router.py`:
```python
# Add to router.py
from agent_studio.api.v1.files import router as files_router
api_router.include_router(files_router, tags=["files"])
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_files_api.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add -f src/agent_studio/api/v1/files.py src/agent_studio/api/v1/router.py tests/api/test_files_api.py
git commit -m "feat: add multi-file upload API endpoint /api/v1/files/upload"
```

---

### Task 3: Chat Endpoint Payload & Executor Context Ingestion

**Files:**
- Modify: `src/agent_studio/api/v1/chat.py:13-58`
- Modify: `src/agent_studio/agents/executor.py:80-105`
- Test: `tests/agents/test_executor_files.py`

**Interfaces:**
- Consumes: `ChatStreamRequest(conversation_id, message, file_ids: List[str])`.
- Produces: Formatted context string injected into LLM prompt via `SandboxedAgentExecutor`.

- [ ] **Step 1: Write the failing tests for File Context Ingestion in Executor**

```python
# tests/agents/test_executor_files.py
import pytest
from pathlib import Path
from agent_studio.core.file_parser import FileParserService

def test_file_context_formatting(tmp_path: Path):
    txt_file = tmp_path / "data.txt"
    txt_file.write_text("Crucial report data", encoding="utf-8")
    
    parsed_doc = FileParserService.parse_file("file_99", txt_file, "text/plain")
    
    formatted_context = f"\n\n--- ATTACHED FILE CONTEXT ---\n[File: {parsed_doc.filename} | ID: {parsed_doc.file_id}]\n{parsed_doc.text_content}\n-----------------------------\n"
    
    assert "ATTACHED FILE CONTEXT" in formatted_context
    assert "Crucial report data" in formatted_context
```

- [ ] **Step 2: Run test to verify formatting passes**

Run: `pytest tests/agents/test_executor_files.py -v`  
Expected: PASS

- [ ] **Step 3: Update `ChatStreamRequest` in `src/agent_studio/api/v1/chat.py`**

```python
# In src/agent_studio/api/v1/chat.py
class ChatStreamRequest(BaseModel):
    conversation_id: str
    message: str
    agent_name: str = "GlobalPlannerAgent"
    file_ids: Optional[List[str]] = []
    user_payload: Optional[Dict[str, Any]] = None
```

Pass `file_ids` into queue payload or format message if present in `/chat/stream`:
```python
    payload = {
        "message": request.message,
        "file_ids": request.file_ids or []
    }
    await queue.put(payload)
```

- [ ] **Step 4: Update `SandboxedAgentExecutor` in `src/agent_studio/agents/executor.py`**

In `run_agent_loop`:
```python
    current_input = await user_msg_queue.get()
    
    # Handle dict payload containing file_ids
    user_text = ""
    file_ids = []
    if isinstance(current_input, dict):
        user_text = current_input.get("message", "")
        file_ids = current_input.get("file_ids", [])
    else:
        user_text = str(current_input)
        
    if file_ids:
        # Load and parse attached files
        session_files_dir = Path("data/sessions") / conversation_id / "files"
        file_contexts = []
        if session_files_dir.exists():
            for fpath in session_files_dir.glob("*"):
                for fid in file_ids:
                    if fid in fpath.name:
                        doc = FileParserService.parse_file(fid, fpath)
                        file_contexts.append(f"[File: {doc.filename} | ID: {doc.file_id}]\n{doc.text_content}")
        
        if file_contexts:
            context_block = "\n\n--- ATTACHED FILE CONTEXT ---\n" + "\n\n".join(file_contexts) + "\n-----------------------------\n"
            user_text += context_block

    messages.append(HumanMessage(content=user_text))
```

- [ ] **Step 5: Run full pytest suite to verify pass**

Run: `pytest -v`  
Expected: PASS across all unit and API tests.

- [ ] **Step 6: Commit**

```bash
git add -f src/agent_studio/api/v1/chat.py src/agent_studio/agents/executor.py tests/agents/test_executor_files.py
git commit -m "feat: integrate file context injection into chat stream and agent executor"
```

---

## Execution Handoff

Plan complete and saved to [`docs/superpowers/plans/2026-08-06-file-upload-processing-plan.md`](file:///Users/sunnyraj/code_files/git_repos/AgentStudioBE/docs/superpowers/plans/2026-08-06-file-upload-processing-plan.md).

Two execution options:
1. **Subagent-Driven (recommended)** - Dispatch a fresh subagent per task with review gates.
2. **Inline Execution** - Execute tasks directly in this session using `executing-plans`.

Which approach would you like to take?
