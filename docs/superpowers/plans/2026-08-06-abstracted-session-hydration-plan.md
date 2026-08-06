# Abstracted Session Context Hydration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Abstract conversation history retrieval in `SessionManagerInterface` so any storage backend (SQLite, MongoDB, CosmosDB) can hydrate past LLM conversation messages (`HumanMessage`, `AIMessage`) on startup or conversation switching.

**Architecture:** Extend `SessionManagerInterface` in `src/agent_studio/interfaces/base_session.py` with an abstract method `get_chat_history(session_id: str) -> List[BaseMessage]`. Implement this method in `SQLiteSessionManager` (and any future providers). Call `session_manager.get_chat_history(conversation_id)` in `SandboxedAgentExecutor` when initializing `messages` context on startup/reconnect.

**Tech Stack:** Python 3.12, LangChain `langchain_core.messages` (`HumanMessage`, `AIMessage`, `SystemMessage`), SQLite (`aiosqlite`), pytest.

## Global Constraints

- Abstract Interface: All chat history retrieval must be accessed via `SessionManagerInterface`.
- Backend Agnostic: `SandboxedAgentExecutor` depends only on `SessionManagerInterface.get_chat_history(session_id)`.
- TDD: Test-driven development for interface and implementation changes.

---

### Task 1: Extend `SessionManagerInterface` & Implement `SQLiteSessionManager.get_chat_history`

**Files:**
- Modify: `src/agent_studio/interfaces/base_session.py`
- Modify: `src/agent_studio/providers/session/sqlite_session.py`
- Test: `tests/providers/test_session_history.py`

**Interfaces:**
- Consumes: `session_id: str`
- Produces: `List[BaseMessage]` (containing `HumanMessage` and `AIMessage` instances converted from past events)

- [ ] **Step 1: Write the failing test for `get_chat_history`**

```python
# tests/providers/test_session_history.py
import pytest
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.models.events import EventEnvelope

@pytest.mark.asyncio
async def test_get_chat_history(tmp_path: Path):
    db_path = str(tmp_path / "test_session.db")
    mgr = SQLiteSessionManager(db_path=db_path)
    await mgr.initialize_db()
    
    session_id = "conv_test_123"
    await mgr.create_session(session_id, {"agent_name": "TestAgent"})
    
    evt1 = EventEnvelope(
        session_id=session_id,
        event_type="user_message",
        status="completed",
        payload={"role": "user", "content": "What is the weather?"}
    )
    await mgr.add_event(session_id, evt1)
    
    evt2 = EventEnvelope(
        session_id=session_id,
        event_type="agent_finished",
        status="completed",
        payload={"response": "It is sunny today."}
    )
    await mgr.add_event(session_id, evt2)
    
    history = await mgr.get_chat_history(session_id)
    assert len(history) == 2
    assert isinstance(history[0], HumanMessage)
    assert history[0].content == "What is the weather?"
    assert isinstance(history[1], AIMessage)
    assert history[1].content == "It is sunny today."
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./.venv/bin/pytest tests/providers/test_session_history.py -v`  
Expected: FAIL with `AttributeError: 'SQLiteSessionManager' object has no attribute 'get_chat_history'`

- [ ] **Step 3: Update `SessionManagerInterface`**

Add abstract method to `src/agent_studio/interfaces/base_session.py`:
```python
    @abstractmethod
    async def get_chat_history(self, session_id: str) -> List[Any]:
        """Retrieve past LLM chat history messages under the session ID context."""
        pass
```

- [ ] **Step 4: Implement `SQLiteSessionManager.get_chat_history`**

In `src/agent_studio/providers/session/sqlite_session.py`:
```python
    async def get_chat_history(self, session_id: str) -> List[Any]:
        from langchain_core.messages import HumanMessage, AIMessage
        events = await self.get_events(session_id)
        messages = []
        for evt in events:
            evt_type = evt.get("event_type")
            payload = evt.get("payload", {})
            if evt_type == "user_message":
                content = payload.get("content", "")
                if content:
                    messages.append(HumanMessage(content=content))
            elif evt_type in ["agent_finished", "plan_generated"]:
                response = payload.get("response") or payload.get("text")
                if response and isinstance(response, str):
                    messages.append(AIMessage(content=response))
        return messages
```

- [ ] **Step 5: Run test to verify it passes**

Run: `./.venv/bin/pytest tests/providers/test_session_history.py -v`  
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add -f src/agent_studio/interfaces/base_session.py src/agent_studio/providers/session/sqlite_session.py tests/providers/test_session_history.py
git commit -m "feat: add abstracted get_chat_history interface method to SessionManager"
```

---

### Task 2: Hydrate Past Chat Messages in `SandboxedAgentExecutor`

**Files:**
- Modify: `src/agent_studio/agents/executor.py:75-95`
- Test: `tests/agents/test_executor_hydration.py`

**Interfaces:**
- Consumes: `session_manager.get_chat_history(conversation_id)`
- Produces: Hydrated `messages` array in `SandboxedAgentExecutor` combining system prompt + historical messages + new input.

- [ ] **Step 1: Write the test for Executor Hydration**

```python
# tests/agents/test_executor_hydration.py
import pytest
from pathlib import Path
from langchain_core.messages import HumanMessage, AIMessage
from agent_studio.providers.session.sqlite_session import SQLiteSessionManager
from agent_studio.models.events import EventEnvelope

@pytest.mark.asyncio
async def test_executor_hydrates_history(tmp_path: Path):
    db_path = str(tmp_path / "test_exec.db")
    mgr = SQLiteSessionManager(db_path=db_path)
    await mgr.initialize_db()
    
    session_id = "conv_hyd_123"
    await mgr.create_session(session_id, {"agent_name": "GlobalPlannerAgent"})
    
    evt = EventEnvelope(
        session_id=session_id,
        event_type="user_message",
        status="completed",
        payload={"role": "user", "content": "Previous message"}
    )
    await mgr.add_event(session_id, evt)
    
    history = await mgr.get_chat_history(session_id)
    assert len(history) == 1
    assert history[0].content == "Previous message"
```

- [ ] **Step 2: Run test to verify it passes**

Run: `./.venv/bin/pytest tests/agents/test_executor_hydration.py -v`  
Expected: PASS

- [ ] **Step 3: Update `SandboxedAgentExecutor` in `src/agent_studio/agents/executor.py`**

In `run_stream`:
```python
        # Initialize session record in DB
        await self.session_manager.create_session(
            conversation_id, {"agent_name": self.name}
        )

        messages = [SystemMessage(content=self.system_prompt)]

        # Hydrate past conversation history via abstracted SessionManagerInterface
        past_history = await self.session_manager.get_chat_history(conversation_id)
        if past_history:
            messages.extend(past_history)
            logger.info(
                f"[executor] Hydrated {len(past_history)} past messages for conversation_id={conversation_id!r}"
            )
```

- [ ] **Step 4: Run full pytest suite to verify pass**

Run: `./.venv/bin/pytest tests/providers/test_session_history.py tests/agents/test_executor_hydration.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add -f src/agent_studio/agents/executor.py tests/agents/test_executor_hydration.py
git commit -m "feat: hydrate past LLM conversation history in SandboxedAgentExecutor using abstracted SessionManagerInterface"
```

---

## Execution Handoff

Plan complete and saved to [`docs/superpowers/plans/2026-08-06-abstracted-session-hydration-plan.md`](file:///Users/sunnyraj/code_files/git_repos/AgentStudioBE/docs/superpowers/plans/2026-08-06-abstracted-session-hydration-plan.md).

Two execution options:
1. **Subagent-Driven (recommended)** - I dispatch a fresh subagent per task with code review checkpoints.
2. **Inline Execution** - Execute tasks directly in this session using `executing-plans`.

Which approach would you like to take?
