# Backend API Integration Specification
**Document Version:** 1.0.0  
**Target UI:** Agent Studio Console (Generic Agent Console)

This document specifies the exact API endpoints, request payloads, response payloads, database schema, and event streaming format required to implement a backend compatible with the Agent Studio Console.

---

## 1. API Endpoint Registry

All endpoints must be prefixed with `/api/v1`.

| Endpoint | Method | Description |
| --- | --- | --- |
| `/health` | `GET` | Verify API server status and connection health. |
| `/conversations` | `GET` | List all historical conversations. |
| `/conversations` | `POST` | Create a new conversation session. |
| `/conversations/{id}` | `DELETE` | Delete a conversation and its logs. |
| `/conversations/{id}/events` | `GET` | Fetch all historical logs/events for a conversation. |
| `/chat/stream` | `POST` | (SSE) Submit a user prompt and stream execution events. |
| `/hitl` | `POST` | Submit human-in-the-loop decisions or form data. |
| `/tools` | `GET` | Enumerate available tools, their schemas, and descriptions. |
| `/agents` | `GET` | Enumerate available system agents and roles. |


---

## 2. Endpoint Specifications

### 2.1 Health Check
* **Endpoint:** `GET /api/v1/health`
* **Response Output (`200 OK`):**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "uptime_seconds": 15640
}
```

### 2.2 List Conversations
* **Endpoint:** `GET /api/v1/conversations`
* **Response Output (`200 OK`):**
```json
[
  {
    "id": "cnv_stripe_billing",
    "title": "Implement Stripe Coupon Validation",
    "created_at": "2026-08-04T10:00:00.000Z"
  },
  {
    "id": "cnv_tokyo_travel",
    "title": "Tokyo 3-Day Itinerary Planner",
    "created_at": "2026-08-04T12:30:00.000Z"
  }
]
```

### 2.3 Create Conversation
* **Endpoint:** `POST /api/v1/conversations`
* **Request Input:**
```json
{
  "title": "My New Agent Run"
}
```
* **Response Output (`201 Created`):**
```json
{
  "id": "cnv_456e7890-e89b-12d3",
  "title": "My New Agent Run",
  "created_at": "2026-08-04T22:15:00.000Z"
}
```

### 2.4 Delete Conversation
* **Endpoint:** `DELETE /api/v1/conversations/{id}`
* **Response Output (`200 OK`):**
```json
{
  "message": "Conversation cnv_stripe_billing successfully deleted."
}
```

### 2.5 Get Conversation History Logs
* **Endpoint:** `GET /api/v1/conversations/{id}/events`
* **Response Output (`200 OK`):** Returns a list of structured telemetry events matching the Event Schema (see Section 3).
```json
[
  {
    "event_id": "evt_1",
    "session_id": "ses_99",
    "conversation_id": "cnv_stripe_billing",
    "run_id": "run_1",
    "timestamp": "2026-08-04T10:00:00.000Z",
    "event_type": "user_message",
    "status": "completed",
    "payload": {
      "role": "user",
      "content": "Analyze the codebase."
    }
  }
]
```

### 2.6 Human-In-The-Loop (HITL) Submit Response
* **Endpoint:** `POST /api/v1/hitl`
* **Request Input:**
```json
{
  "hitl_id": "hitl_stripe_validation",
  "response": {
    "validation_method": "Stripe API Fetching",
    "cache_ttl_minutes": 60
  }
}
```
* **Response Output (`200 OK`):**
```json
{
  "status": "accepted",
  "message": "HITL decision successfully routed to planner loop."
}
```

### 2.7 List Available Tools
* **Endpoint:** `GET /api/v1/tools`
* **Response Output (`200 OK`):**
```json
[
  {
    "name": "view_file",
    "description": "Read file contents from the workspace.",
    "schema": {
      "type": "object",
      "properties": {
        "AbsolutePath": { "type": "string", "description": "Absolute path to file" }
      },
      "required": ["AbsolutePath"]
    }
  },
  {
    "name": "search_web",
    "description": "Perform search query across web search providers.",
    "schema": {
      "type": "object",
      "properties": {
        "query": { "type": "string", "description": "Web search query terms" }
      },
      "required": ["query"]
    }
  }
]
```

### 2.8 List Available Agents
* **Endpoint:** `GET /api/v1/agents`
* **Response Output (`200 OK`):**
```json
[
  {
    "name": "ResearchAgent",
    "description": "Responsible for search, browsing docs, and extracting technical context.",
    "tools": ["search_web", "view_file"]
  },
  {
    "name": "BillingAgent",
    "description": "Responsible for code changes, writing payment controllers, and integrations.",
    "tools": ["view_file", "write_file"]
  }
]
```

---

## 3. Streaming Chat API & SSE Event Schema


### 3.1 Streaming Request
* **Endpoint:** `POST /api/v1/chat/stream`
* **Request Input:**
```json
{
  "conversation_id": "cnv_stripe_billing",
  "message": "Update Billing Flow"
}
```
* **Streaming Protocol:** Server-Sent Events (SSE). The response header must be `text/event-stream`.

> [!IMPORTANT]
> **Stream Yield Constraint**: The backend SSE stream generator must **never** yield the user's own `user_message` prompt back to the frontend. The frontend already renders user messages locally upon clicking Send. Yielding it again in the stream will result in duplicate user messages appearing on the screen. The backend should only record/save the user message to the database, and only yield agent execution events (`agent_thinking`, `tool_started`, `agent_message`) over the SSE stream.

* **SSE Line Format:**
```text
event: message
data: { ...JSON event... }
```

### 3.2 Common Event Envelope Schema
Every item pushed through the SSE stream must be a JSON object conforming to this schema:

```json
{
  "event_id": "string (unique UUID)",
  "session_id": "string",
  "conversation_id": "string",
  "run_id": "string",
  "timestamp": "string (ISO 8601 UTC)",
  "event_type": "user_message | agent_message | agent_thinking | tool_started | tool_completed | tool_failed | hitl_request | hitl_response",
  "status": "running | completed | failed | waiting_hitl",
  "payload": {
    "content": "string (for user_message and agent_message)",
    "text": "string (reasoning log for agent_thinking)",
    "tool_name": "string (for tool_* events)",
    "input": "object (tool input JSON)",
    "output": "string/object (tool execution output)",
    "error": "string (error messages if tool_failed)",
    "duration_ms": "number (latency measurement)",
    "hitl_id": "string (for hitl_request)",
    "prompt": "string (verification prompt for user)",
    "options_schema": "object (JSON Schema defining form elements for HITL)"
  }
}
```

---

## 4. Database Schema Guidance (SQLite)

To support this API, the backend should implement a local relational storage engine (defaulting to a local SQLite database file). Here is a recommended SQLite layout:

```sql
-- Conversations Table
CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- Telemetry Event Logs Table
CREATE TABLE IF NOT EXISTS event_logs (
    event_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    conversation_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    event_type TEXT NOT NULL,
    status TEXT NOT NULL,
    payload TEXT NOT NULL, -- JSON string serialization
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);

-- Indexing for fast retrieval of timeline logs
CREATE INDEX IF NOT EXISTS idx_events_conversation_id ON event_logs(conversation_id);
```

---

## 5. Reference Implementation (Python / FastAPI)

Here is a fully functional backend template using **FastAPI** and **SQLite** to get started:

```python
import os
import json
import sqlite3
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Agent Studio Backend API")

# Configure CORS so the static UI container can communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = os.getenv("SQLITE_DB_PATH", "agent_studio.db")

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS event_logs (
            event_id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            conversation_id TEXT NOT NULL,
            run_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            event_type TEXT NOT NULL,
            status TEXT NOT NULL,
            payload TEXT NOT NULL
        )""")

init_db()

class ConversationCreate(BaseModel):
    title: str

class ChatRequest(BaseModel):
    conversation_id: str
    message: str

class HitlResponse(BaseModel):
    hitl_id: str
    response: dict

@app.get("/api/v1/health")
def health():
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/api/v1/tools")
def list_tools():
    return [
        {
            "name": "view_file",
            "description": "Read file contents from the workspace.",
            "schema": {
                "type": "object",
                "properties": {
                    "AbsolutePath": { "type": "string", "description": "Absolute path to file" }
                },
                "required": ["AbsolutePath"]
            }
        },
        {
            "name": "search_web",
            "description": "Perform search query across web search providers.",
            "schema": {
                "type": "object",
                "properties": {
                    "query": { "type": "string", "description": "Web search query terms" }
                },
                "required": ["query"]
            }
        }
    ]

@app.get("/api/v1/agents")
def list_agents():
    return [
        {
            "name": "ResearchAgent",
            "description": "Responsible for search, browsing docs, and extracting technical context.",
            "tools": ["search_web", "view_file"]
        },
        {
            "name": "BillingAgent",
            "description": "Responsible for code changes, writing payment controllers, and integrations.",
            "tools": ["view_file", "write_file"]
        }
    ]

@app.get("/api/v1/conversations")
def list_conversations():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, created_at FROM conversations ORDER BY created_at DESC")
        return [{"id": r[0], "title": r[1], "created_at": r[2]} for r in cursor.fetchall()]

@app.post("/api/v1/conversations", status_code=201)
def create_conversation(data: ConversationCreate):
    import uuid
    from datetime import datetime
    conv_id = f"cnv_{uuid.uuid4().hex[:8]}"
    created_at = datetime.utcnow().isoformat() + "Z"
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            "INSERT INTO conversations (id, title, created_at) VALUES (?, ?, ?)",
            (conv_id, data.title, created_at)
        )
    return {"id": conv_id, "title": data.title, "created_at": created_at}

@app.delete("/api/v1/conversations/{id}")
def delete_conversation(id: str):
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("DELETE FROM conversations WHERE id = ?", (id,))
        conn.execute("DELETE FROM event_logs WHERE conversation_id = ?", (id,))
    return {"message": "Deleted successfully."}

@app.get("/api/v1/conversations/{id}/events")
def get_events(id: str):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT event_id, session_id, conversation_id, run_id, timestamp, event_type, status, payload FROM event_logs WHERE conversation_id = ? ORDER BY timestamp ASC", (id,))
        return [
            {
                "event_id": r[0],
                "session_id": r[1],
                "conversation_id": r[2],
                "run_id": r[3],
                "timestamp": r[4],
                "event_type": r[5],
                "status": r[6],
                "payload": json.loads(r[7])
            } for r in cursor.fetchall()
        ]

@app.post("/api/v1/chat/stream")
def stream_chat(data: ChatRequest):
    import time
    import uuid
    from datetime import datetime

    def event_generator():
        # Step 1: Push User Message Event to Database and Stream
        user_evt = {
            "event_id": f"evt_{uuid.uuid4().hex[:8]}",
            "session_id": "ses_interactive",
            "conversation_id": data.conversation_id,
            "run_id": "run_1",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": "user_message",
            "status": "completed",
            "payload": {"role": "user", "content": data.message}
        }
        with sqlite3.connect(DB_FILE) as conn:
            conn.execute(
                "INSERT INTO event_logs VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (user_evt["event_id"], user_evt["session_id"], user_evt["conversation_id"], user_evt["run_id"], user_evt["timestamp"], user_evt["event_type"], user_evt["status"], json.dumps(user_evt["payload"]))
            )
        yield f"event: message\ndata: {json.dumps(user_evt)}\n\n"
        time.sleep(0.5)

        # Step 2: Push Agent Thinking Event
        think_evt = {
            "event_id": f"evt_{uuid.uuid4().hex[:8]}",
            "session_id": "ses_interactive",
            "conversation_id": data.conversation_id,
            "run_id": "run_1",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": "agent_thinking",
            "status": "running",
            "payload": {"text": "Analyzing query and mapping execution steps."}
        }
        yield f"event: message\ndata: {json.dumps(think_evt)}\n\n"
        time.sleep(1.0)

        # Add more steps or link up to your custom LangGraph/CrewAI execution loop here...

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/api/v1/hitl")
def submit_hitl(data: HitlResponse):
    # Process or cache human decisions in database/memory queues to resume agent planning execution
    return {"status": "accepted"}
```

---

## 6. Model Context Protocol (MCP) Integration

Model Context Protocol (MCP) enables the backend agent to access data and execute tools across external services (like database query runners, local filesystem servers, and GitHub integration wrappers).

### 6.1 Architectural Execution Flow
The frontend console does **not** communicate with MCP servers directly. Instead, the backend agent runtime encapsulates the connection:

```
+-----------------+           Discovered Tools            +-----------------+
|  Backend Agent  | <-----------------------------------> |   MCP Server    |
|   Runtime API   |                                       | (Postgres/Git)  |
+--------+--------+                                       +-----------------+
         |
         | Pushes Execution Telemetry (SSE Event Bus)
         v
+-----------------+
|  Frontend UI    | (Displays MCP tool logs in Tracer)
+-----------------+
```

When the backend triggers an MCP tool:
1. It starts execution and streams a `tool_started` event containing the tool parameters.
2. Once the MCP server returns the data, the backend streams a `tool_completed` (or `tool_failed`) event.
3. The UI renders this inside the **Tool call inspector** and the **Tracer timeline**.

### 6.2 Future MCP Observability Endpoints (Phase 3 Extensions)
To support direct management of backend-connected MCP servers from the frontend interface, the following REST endpoints should be supported by the backend:

#### 1. List Active MCP Connections
* **Endpoint:** `GET /api/v1/mcp/servers`
* **Response Payload (`200 OK`):**
```json
[
  {
    "server_name": "postgres_db_mcp",
    "status": "connected",
    "uri": "http://localhost:5001",
    "tools": [
      {
        "name": "postgres_query",
        "description": "Run select query statements against application DB schema."
      }
    ]
  }
]
```

#### 2. Register New MCP Server
* **Endpoint:** `POST /api/v1/mcp/servers`
* **Request Payload:**
```json
{
  "server_name": "github_mcp",
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-github"],
  "env": {
    "GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_xxxxxxxxxxxx"
  }
}
```
* **Response Payload (`201 Created`):**
```json
{
  "server_name": "github_mcp",
  "status": "initializing",
  "message": "GitHub MCP spawned in subprocess successfully."
}
```

