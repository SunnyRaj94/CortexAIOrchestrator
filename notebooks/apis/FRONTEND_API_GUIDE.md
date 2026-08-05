# 🚀 Agent Studio Backend — Frontend Integration Guide

This guide provides a comprehensive reference for integrating the Agent Studio Backend API into a frontend client (React, Next.js, Vue, vanilla JS, mobile apps, etc.).

---

## 📌 Global Configuration

- **Base URL**: `http://localhost:8000/api/v1`
- **Content-Type**: `application/json` (unless using Server-Sent Events)
- **CORS**: Enabled for all origins (`*`)

---

## 👤 User Object & `user_payload` Schema

When calling APIs, pass user context via the `user_payload` object.

### `UserPayload` Structure
```typescript
interface UserPayload {
  user_id?: string;      // e.g. "user_6f1c9652" (Validated against database if provided)
  user_name?: string;    // e.g. "Sunny Raj"
  tenant_id?: string;    // e.g. "tenant_acme" (Optional)
  org_id?: string;       // e.g. "org_engineering" (Optional)
  email?: string;        // e.g. "sunny@example.com" (Optional)
  role?: string;         // e.g. "admin" | "user" (Optional)
  extra?: Record<string, any>; // Arbitrary metadata (Optional)
}
```

---

## 📋 Endpoint Reference

---

### 1. 🏥 Health Check

#### `GET /api/v1/health`
Check backend server status environment information.

- **Query Parameters**: None
- **Request Body**: None
- **Response**: `200 OK`
```json
{
  "status": "healthy",
  "environment": "local",
  "database_path": "data/agent_studio.db",
  "pid": 12345
}
```

---

### 2. 👤 User Management

#### `POST /api/v1/users`
Register a new user in the system. The server auto-generates a unique `user_id`.

- **Request Body**:
```json
{
  "user_name": "Sunny Raj",
  "email": "sunny@example.com",
  "tenant_id": "tenant_acme",
  "org_id": "org_engineering",
  "role": "admin",
  "extra": {
    "theme": "dark"
  }
}
```
- **Responses**:
  - `201 Created`: Returns created User object with `user_id`.
  - `409 Conflict`: If `email` already exists for an active user.

```json
{
  "user_id": "user_6f1c9652",
  "user_name": "Sunny Raj",
  "email": "sunny@example.com",
  "tenant_id": "tenant_acme",
  "org_id": "org_engineering",
  "role": "admin",
  "extra": {"theme": "dark"},
  "is_active": true,
  "created_at": "2026-08-05T06:00:00.000Z",
  "updated_at": "2026-08-05T06:00:00.000Z"
}
```

---

#### `GET /api/v1/users`
List active users in the system.

- **Query Parameters**:
  - `tenant_id` (optional, string): Filter users by tenant ID.
  - `include_inactive` (optional, boolean, default: `false`): Set `true` to include soft-deleted users.
- **Response**: `200 OK` (Array of User objects)

---

#### `GET /api/v1/users/{user_id}`
Fetch single user profile by ID.

- **Response**:
  - `200 OK`: User object
  - `404 Not Found`: If `user_id` does not exist.

---

#### `PUT /api/v1/users/{user_id}`
Update user profile fields (partial updates allowed).

- **Request Body**: (all fields optional)
```json
{
  "user_name": "Sunny Raj (Updated)",
  "role": "super_admin"
}
```
- **Response**:
  - `200 OK`: Updated User object
  - `404 Not Found`: If user doesn't exist or is deactivated.

---

#### `DELETE /api/v1/users/{user_id}`
Soft-delete a user (`is_active = false`).

- **Response**:
  - `200 OK`: `{"status": "deleted", "user_id": "user_6f1c9652"}`
  - `404 Not Found`: If already deleted or not found.

---

### 3. 💬 Conversations

#### `POST /api/v1/conversations`
Create a new conversation session.

- **Request Body**:
```json
{
  "conversation_id": "conv_12345678", // Optional; auto-generated if omitted
  "agent_name": "ResearchAgent",     // Default: "ResearchAgent"
  "title": "Quantum Computing Chat",   // Optional
  "user_payload": {
    "user_id": "user_6f1c9652",
    "user_name": "Sunny Raj",
    "tenant_id": "tenant_acme"
  },
  "metadata": {
    "client": "web_frontend"
  }
}
```
- **Validation Note**: If `user_payload.user_id` is supplied, it **must** exist in the users table, otherwise endpoint returns `404 Not Found`. If omitted, creation succeeds (backward compatible).
- **Response**: `201 Created`
```json
{
  "id": "conv_12345678",
  "conversation_id": "conv_12345678",
  "session_id": "conv_12345678",
  "title": "Quantum Computing Chat",
  "agent_name": "ResearchAgent",
  "user_payload": {...},
  "status": "created"
}
```

---

#### `GET /api/v1/conversations`
List all conversations across the system.

- **Query Parameters**: None
- **Response**: `200 OK` (Array of conversation summary objects)

---

#### `GET /api/v1/conversations/user/{user_id}`
List conversations tied to a specific user.

- **Path Parameter**: `user_id` (string)
- **Query Parameter**: `tenant_id` (optional, string)
- **Response**: `200 OK` (Array of session objects)

---

#### `GET /api/v1/conversations/{session_id}/events`
Fetch persistent event history for a conversation.

- **Path Parameter**: `session_id` or `conversation_id`
- **Response**: `200 OK` (Array of event envelopes)

---

#### `DELETE /api/v1/conversations/{session_id}`
Delete a conversation and all its associated event logs.

- **Response**: `200 OK`

---

### 4. 🔴 Chat & Real-Time Streaming (SSE)

#### `GET /api/v1/conversations/{conversation_id}/stream`
Opens a **Server-Sent Events (SSE)** stream connection to receive live thinking, tool outputs, and assistant messages.

- **Headers**: `Accept: text/event-stream`
- **Query Parameters**:
  - `prompt` / `message` / `q` (optional, string): Initial message to start the stream with.
  - `agent_name` (optional, string, default: `"ResearchAgent"`)
- **Frontend Usage (JavaScript `EventSource` / `sseclient`)**:
```javascript
const eventSource = new EventSource(
  `http://localhost:8000/api/v1/conversations/conv_12345678/stream?prompt=Hello&agent_name=ResearchAgent`
);

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log("Received Event:", data.event_type, data.status, data.payload);
  
  if (data.event_type === "agent_finished") {
    eventSource.close();
  }
};
```

---

#### SSE Event Payload Schema
Every SSE message data object follows this structure:

```typescript
interface EventEnvelope {
  event_id: string;
  session_id: string;
  conversation_id: string;
  run_id: string;
  event_type: "agent_started" | "user_message" | "agent_thinking" | "agent_response" | "tool_started" | "tool_completed" | "tool_failed" | "hitl_request" | "agent_finished" | "exception";
  status: "running" | "completed" | "failed" | "waiting_hitl";
  payload: Record<string, any>;
  timestamp: string;
}
```

#### Event Type Distinction & UI Behavior

1. **`agent_thinking`**:
   - Emitted during reasoning, scratchpad planning, or tool call steps.
   - Payload: `{"text": "Scanning repository files..."}`
   - **UI Rendering**: Render inside the collapsible purple italic Agent Thinking Block.

2. **`agent_response`**:
   - Emitted for the final text response output to the user.
   - Payload: `{"content": "Python is a high-level programming language..."}`
   - **UI Rendering**: Render inside the main indigo Agent Answer Block.

3. **Slash Command Agent Switch**:
   - Sending `/agent <agent_name> <your message>` (e.g. `/agent billing_agent check invoice logic`) temporarily loads `<agent_name>.yaml` settings (system prompt, model, tools) for that single message turn.

---

#### `POST /api/v1/chat/stream`
Send a follow-up message to an already active SSE conversation stream.

- **Request Body**:
```json
{
  "conversation_id": "conv_12345678",
  "message": "Explain in simpler terms",
  "agent_name": "ResearchAgent",
  "user_payload": {
    "user_id": "user_6f1c9652"
  }
}
```
- **Response**: `200 OK` -> `{"status": "queued", "conversation_id": "conv_12345678"}`

---

#### `POST /api/v1/conversations/{conversation_id}/messages`
Alternative REST endpoint to push user messages into a conversation queue.

- **Request Body**:
```json
{
  "message": "What is machine learning?",
  "user_payload": {
    "user_id": "user_6f1c9652"
  }
}
```

---

### 5. 🤖 Agents & Tools Introspection

#### `GET /api/v1/agents`
List all configured AI agents available in the backend.

- **Response**: `200 OK`
```json
[
  {
    "name": "ResearchAgent",
    "description": "Responsible for search, technical web browsing, and information synthesis.",
    "model": {
      "provider": "openai",
      "model_id": "gemma-4-e4b",
      "temperature": 0.1
    },
    "sandbox": {
      "max_execution_time_seconds": 120,
      "max_tool_iterations": 10
    }
  }
]
```

---

#### `GET /api/v1/tools`
List registered tools available to agents.

- **Response**: `200 OK`

---

### 6. ✋ Human-In-The-Loop (HITL)

#### `GET /api/v1/hitl/requests`
List tool executions currently waiting for human approval.

- **Response**: `200 OK`

---

#### `POST /api/v1/hitl/approve`
Approve or reject a pending tool execution request.

- **Request Body**:
```json
{
  "request_id": "req_123456",
  "approved": true
}
```
- **Response**: `200 OK` -> `{"status": "resolved", "approved": true}`

---

### 7. 🔌 MCP (Model Context Protocol) Servers

#### `GET /api/v1/mcp/servers`
List active MCP server subprocesses.

#### `POST /api/v1/mcp/servers`
Register and spawn a new MCP server.

- **Request Body**:
```json
{
  "server_name": "filesystem_mcp",
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "./workspace"],
  "env": {}
}
```

---

## 🚦 Error Codes Summary

| Status Code | Meaning | Common Cause |
|---|---|---|
| `200 OK` / `201 Created` | Success | Request succeeded |
| `400 Bad Request` | Invalid params | Invalid payload or missing fields |
| `404 Not Found` | Resource missing | `user_id` or `conversation_id` does not exist |
| `409 Conflict` | Conflict | User registration with duplicate `email` |
| `500 Internal Error` | Backend error | Unhandled backend exception |
