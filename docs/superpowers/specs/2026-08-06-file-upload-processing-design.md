# Design Specification: Multi-File Upload & In-Session Processing Pipeline

**Date:** 2026-08-06  
**Status:** Approved  
**Target Component:** `AgentStudioBE` (API, File Storage, Parsing Engine, Agent Executor) & Frontend Integration  

---

## 1. Overview & Objectives

This specification defines the multi-file upload and document processing architecture for **AgentStudio**. Users will be able to upload multiple files at once (.txt, .md, .csv, .pdf, .docx, .pptx, .xlsx, images) directly from the UI. 

The backend will store these files, parse their contents using dedicated format extractors, and inject the parsed document context into the active session queue for the LLM/Agent. The architecture provides a clean separation between **in-session context processing** (default) and future **RAG indexing** capabilities.

---

## 2. Architecture & Data Flow

```
[ Frontend UI ]
      │
      │ 1. POST /api/v1/files/upload (multipart/form-data)
      ▼
[ File Upload Router: api/v1/files.py ]
      │
      │ 2. Save raw files to session disk storage
      ▼
[ Session Storage: data/sessions/{conversation_id}/files/ ]
      │
      │ 3. Return file_ids & metadata to Frontend
      ▼
[ Frontend UI Staging Area ]
      │
      │ 4. POST /chat/stream (message + file_ids)
      ▼
[ Chat Router: api/v1/chat.py ]
      │
      │ 5. Enqueue message & file metadata to session queue
      ▼
[ Agent Executor: agents/executor.py ]
      │
      │ 6. Parse files via FileParserService (core/file_parser.py)
      ▼
[ Prompt Assembly / Tool Context ] ──► [ LLM Model Generation ]
```

---

## 3. Detailed Component Specifications

### 3.1 Backend File Storage & API (`src/agent_studio/api/v1/files.py`)

* **Endpoint**: `POST /api/v1/files/upload`
  * **Input**: Query param `conversation_id: str`, Body `files: List[UploadFile]`
  * **Validation**: Maximum size limit per file (20 MB), file type check.
  * **Response**:
    ```json
    {
      "status": "success",
      "files": [
        {
          "file_id": "file_8f2a1b9c",
          "filename": "sample_data.csv",
          "content_type": "text/csv",
          "size_bytes": 104857,
          "path": "data/sessions/conv_123/files/file_8f2a1b9c_sample_data.csv"
        }
      ]
    }
    ```
* **Endpoint**: `GET /api/v1/files/{file_id}`
  * Returns metadata and download/preview URL for staged files.

---

### 3.2 File Parsing Service (`src/agent_studio/core/file_parser.py`)

Unified extraction service routing by file extension / MIME type:

| File Types | Parser / Library | Processing Strategy |
| :--- | :--- | :--- |
| `.txt`, `.md`, `.json`, `.py` | Native UTF-8 | Read direct plain text string. |
| `.csv`, `.xlsx`, `.xls` | `pandas` / `openpyxl` | Parse sheet names, schema summary, row preview (first 50 rows) or full markdown table. |
| `.pdf` | `pypdf` / `pdfplumber` | Extract page text, headers, and structural text. |
| `.docx` | `python-docx` | Extract paragraphs, headings, and tables. |
| `.pptx` | `python-pptx` | Extract slide titles, body text, and slide notes. |
| `.png`, `.jpg`, `.jpeg`, `.webp` | PIL / Base64 | Base64 encode for vision-capable models or image metadata. |

---

### 3.3 Extended Chat Payload & Executor Processing

* **Schema update (`src/agent_studio/api/v1/chat.py`)**:
  ```python
  class ChatStreamRequest(BaseModel):
      conversation_id: str
      message: str
      file_ids: Optional[List[str]] = []
      agent_name: str = "GlobalPlannerAgent"
      user_payload: Optional[Dict[str, Any]] = None
  ```

* **Executor update (`src/agent_studio/agents/executor.py`)**:
  When dequeuing a message containing `file_ids`, the `SandboxedAgentExecutor`:
  1. Resolves file paths from `file_ids`.
  2. Runs `FileParserService.parse_files(file_ids)`.
  3. Formats text extractions into a structured system/user prompt block:
     ```
     --- ATTACHED FILE CONTEXT ---
     [File: sample_data.csv | ID: file_8f2a1b9c]
     <content summary / parsed text>
     -----------------------------
     ```
  4. Passes context to the LLM generation loop.

---

## 4. Frontend Integration Requirements

1. **Upload UI Component**:
   * Drag-and-drop file dropzone & attachment button accepting `multiple` files.
   * File type whitelist filter (`.txt`, `.md`, `.csv`, `.xlsx`, `.pdf`, `.docx`, `.pptx`, `.png`, `.jpg`).
2. **Staging State & Progress**:
   * Displays upload progress per file.
   * Shows file chips/cards with filename, file size, icon, and deletion action prior to sending prompt.
3. **Chat Request Handler**:
   * Sends `POST /api/v1/files/upload` upon file selection.
   * Collects returned `file_ids` and attaches them when triggering `POST /chat/stream`.

---

## 5. Future RAG Extension Hook

* The `FileParserService` output format is standardized as `ParsedDocument(file_id, metadata, text_chunks)`.
* When a user selects a **RAG Agent** in the future, the backend router can divert the `ParsedDocument` output to a vector DB indexing task (e.g. ChromaDB / Qdrant) instead of inserting the raw text directly into session prompt memory.

---

## 6. Testing & Verification Criteria

* Unit tests for `FileParserService` across `.txt`, `.pdf`, `.docx`, `.xlsx`, `.pptx`, and image files.
* Integration tests verifying `POST /api/v1/files/upload` saves files and returns valid metadata.
* End-to-end test verifying multi-file `POST /chat/stream` includes parsed file context in model execution stream.
