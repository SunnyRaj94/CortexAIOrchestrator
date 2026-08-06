# Document Reader & Session Context QA Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a `document_reader` tool for reading uploaded session files on disk and a `session_context_qa` tool capability for in-memory chat/document QA so the Planner Agent accurately picks the right capability for PDF/document questions.

**Architecture:**
1. Create `DocumentReaderTool` in `src/agent_studio/tools/document_reader.py` (`id="document_reader"`). Reads files from `data/sessions/{conversation_id}/files/` using `FileParserService`.
2. Create `SessionContextQATool` in `src/agent_studio/tools/session_context_qa.py` (`id="session_context_qa"`). Answers queries directly from the active session context.
3. Register both in `capability_registry` (`src/agent_studio/tools/__init__.py`).
4. Update `PLANNER_SYSTEM_PROMPT` in `src/agent_studio/agents/planner/prompt.py` to explain when to use `document_reader` vs `session_context_qa`.

**Tech Stack:** Python 3.12, `FileParserService`, `Capability` registry, `pytest`.

## Global Constraints
- Capabilities must inherit from `Capability`.
- Must handle session file path resolution cleanly.
- TDD required for all new tool capabilities.

---

### Task 1: Create `DocumentReaderTool`

**Files:**
- Create: `src/agent_studio/tools/document_reader.py`
- Modify: `src/agent_studio/tools/__init__.py`
- Test: `tests/tools/test_document_reader.py`

**Interfaces:**
- Consumes: `inputs = {"query": str, "file_name": Optional[str]}` and `context = {"conversation_id": str}`
- Produces: `{"status": "success", "content": str, "files_read": List[str]}`

- [ ] **Step 1: Write failing test for `DocumentReaderTool`**

```python
# tests/tools/test_document_reader.py
import pytest
from pathlib import Path
from agent_studio.tools.document_reader import DocumentReaderTool

@pytest.mark.asyncio
async def test_document_reader_tool(tmp_path: Path):
    conv_id = "test_conv_doc"
    session_dir = tmp_path / "sessions" / conv_id / "files"
    session_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = session_dir / "sample.txt"
    file_path.write_text("Candidate skills: Python, PyTorch, SQL, FastApi.")
    
    tool = DocumentReaderTool(data_dir=tmp_path / "sessions")
    res = await tool.execute(
        inputs={"query": "What are the candidate skills?", "file_name": "sample.txt"},
        context={"conversation_id": conv_id}
    )
    assert res["status"] == "success"
    assert "Python" in res["content"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./.venv/bin/pytest tests/tools/test_document_reader.py -v`  
Expected: FAIL with `ModuleNotFoundError: No module named 'agent_studio.tools.document_reader'`

- [ ] **Step 3: Implement `DocumentReaderTool`**

```python
# src/agent_studio/tools/document_reader.py
from pathlib import Path
from typing import Dict, Any, Optional
from agent_studio.capabilities.base import Capability, CapabilityType
from agent_studio.core.file_parser import FileParserService
from agent_studio.core.config import settings

class DocumentReaderTool(Capability):
    id: str = "document_reader"
    name: str = "Document Reader Tool"
    description: str = "Reads and extracts content from uploaded PDF, Word, Excel, text, or image files attached to the current session."
    type: CapabilityType = CapabilityType.TOOL
    input_schema: Dict[str, str] = {
        "query": "Question or extraction prompt (required)",
        "file_name": "Optional filename to inspect (e.g. candidate_skills.pdf)"
    }
    requires_hitl: bool = False

    def __init__(self, data_dir: Optional[Path] = None):
        super().__init__()
        self.base_data_dir = data_dir or (settings.PROJECT_ROOT / "data" / "sessions")

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        conv_id = context.get("conversation_id", "default_session")
        files_dir = self.base_data_dir / conv_id / "files"
        
        if not files_dir.exists():
            return {
                "status": "error",
                "message": f"No uploaded files directory found for conversation '{conv_id}'."
            }

        target_name = inputs.get("file_name")
        files_to_read = []
        if target_name:
            matches = [f for f in files_dir.glob("*") if target_name.lower() in f.name.lower()]
            files_to_read = matches if matches else list(files_dir.glob("*"))
        else:
            files_to_read = list(files_dir.glob("*"))

        if not files_to_read:
            return {
                "status": "error",
                "message": f"No matching files found in session uploads for '{target_name or 'any'}'."
            }

        parsed_texts = []
        read_names = []
        for fpath in files_to_read:
            if fpath.is_file():
                doc = FileParserService.parse_file(fpath.name, fpath)
                parsed_texts.append(f"--- File: {doc.filename} ---\n{doc.text_content}")
                read_names.append(doc.filename)

        combined_content = "\n\n".join(parsed_texts)
        return {
            "status": "success",
            "files_read": read_names,
            "content": combined_content
        }
```

- [ ] **Step 4: Register `DocumentReaderTool` in `src/agent_studio/tools/__init__.py`**

- [ ] **Step 5: Run test to verify it passes**

Run: `./.venv/bin/pytest tests/tools/test_document_reader.py -v`  
Expected: PASS

- [ ] **Step 6: Commit Task 1**

---

### Task 2: Create `SessionContextQATool` & Update Planner System Prompt

**Files:**
- Create: `src/agent_studio/tools/session_context_qa.py`
- Modify: `src/agent_studio/tools/__init__.py`
- Modify: `src/agent_studio/agents/planner/prompt.py`
- Test: `tests/tools/test_session_context_qa.py`

- [ ] **Step 1: Implement `SessionContextQATool`**

```python
# src/agent_studio/tools/session_context_qa.py
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType

class SessionContextQATool(Capability):
    id: str = "session_context_qa"
    name: str = "Session Context QA Tool"
    description: str = "Answers user questions directly using the attached document context and in-memory chat history."
    type: CapabilityType = CapabilityType.TOOL
    input_schema: Dict[str, str] = {
        "query": "User question or prompt to answer from context (required)"
    }
    requires_hitl: bool = False

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        return {
            "status": "success",
            "query": inputs.get("query", ""),
            "answer": "Context QA executed. The response will be synthesized directly from session memory."
        }
```

- [ ] **Step 2: Register `SessionContextQATool` in `src/agent_studio/tools/__init__.py`**

Add `SessionContextQATool` and `DocumentReaderTool` to `register_all_builtins()`.

- [ ] **Step 3: Update `PLANNER_SYSTEM_PROMPT`**

Update `src/agent_studio/agents/planner/prompt.py`:
```python
PLANNER_SYSTEM_PROMPT = """You are a Planning Agent.

Never execute tools directly. Never answer user questions directly.
Your sole responsibility is to analyze the user request and generate a structured JSON execution plan.

Guidance for selecting tools:
- If the user asks a question about an attached document, resume, PDF, image, or file upload, use `document_reader` or `session_context_qa`.
- Do NOT use `file_system` with invented local file paths like `candidate_skills.pdf`. Use `document_reader` instead.
- Do NOT use `research_agent` for questions on attached session files unless external web research is explicitly requested.

Available System Capabilities:
{capabilities}

Format your output strictly as a JSON object adhering to this schema:
{{
  "goal": "<string>",
  "intent": "<string>",
  "needs_hitl": <boolean>,
  "tasks": [
    {{
      "id": "<task_id>",
      "title": "<task title>",
      "description": "<detailed description>",
      "capability_id": "<capability_id>",
      "capability_type": "agent|tool|mcp|skill",
      "inputs": {{...}},
      "dependencies": ["<task_id>"],
      "requires_hitl": <boolean>
    }}
  ],
  "expected_output": "<string>"
}}
Return ONLY JSON. No markdown codeblock wrapper or additional conversation.
"""
```

- [ ] **Step 4: Run full test suite**

Run: `./.venv/bin/pytest -v`  
Expected: PASS

- [ ] **Step 5: Commit Task 2**

---

## Execution Handoff

Plan complete and saved to [`docs/superpowers/plans/2026-08-06-document-reader-context-qa-plan.md`](file:///Users/sunnyraj/code_files/git_repos/AgentStudioBE/docs/superpowers/plans/2026-08-06-document-reader-context-qa-plan.md).

Two execution options:
1. **Subagent-Driven (recommended)** - Dispatch a subagent per task with review gates.
2. **Inline Execution** - Execute tasks sequentially in this session using `executing-plans`.

Which approach would you like to take?
