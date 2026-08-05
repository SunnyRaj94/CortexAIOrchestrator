# Agent Studio Backend — API Documentation & Reference Guide

This document provides a detailed specification for all REST endpoints, Server-Sent Events (SSE) streaming topics, Human-In-The-Loop (HITL) approval workflows, user payload formats, and slash commands.

---

## 📑 Table of Contents
1. [User Management API](#1-user-management-api)
2. [Conversation API](#2-conversation-api)
3. [Streaming Chat & Event API](#3-streaming-chat--event-api)
4. [Human-In-The-Loop (HITL) Authorization API](#4-human-in-the-loop-hitl-authorization-api)
5. [Slash Commands Reference](#5-slash-commands-reference)
6. [SSE Event Schema Specifications](#6-sse-event-schema-specifications)

---

## 1. User Management API

### `POST /api/v1/users`
Registers a new user in the system. Generates an automatic `user_id` if omitted.

**Request Body**:
```json
{
  "name": "Sunny Raj",
  "email": "sunny@example.com",
  "role": "admin",
  "tenant_id": "tenant_default",
  "metadata": { "department": "AI Research" }
}
```

**Response** (`201 Created`):
```json
{
  "user_id": "user_a1b2c3d4",
  "name": "Sunny Raj",
  "email": "sunny@example.com",
  "role": "admin",
  "tenant_id": "tenant_default",
  "is_active": true,
  "created_at": "2026-08-05T08:00:00Z",
  "metadata": { "department": "AI Research" }
}
```

---

### `GET /api/v1/users`
Lists all registered users.

**Response** (`200 OK`):
```json
[
  {
    "user_id": "user_a1b2c3d4",
    "name": "Sunny Raj",
    "email": "sunny@example.com",
    "role": "admin",
    "tenant_id": "tenant_default",
    "is_active": true,
    "created_at": "2026-08-05T08:00:00Z"
  }
]
```

---

### `GET /api/v1/users/{user_id}`
Retrieves details for a specific user.

**Response** (`200 OK`):
```json
{
  "user_id": "user_a1b2c3d4",
  "name": "Sunny Raj",
  "email": "sunny@example.com",
  "role": "admin",
  "tenant_id": "tenant_default",
  "is_active": true,
  "created_at": "2026-08-05T08:00:00Z"
}
```

---

### `PUT /api/v1/users/{user_id}`
Updates a user profile.

**Request Body**:
```json
{
  "name": "Sunny Raj (Updated)",
  "role": "superadmin",
  "is_active": true
}
```

**Response** (`200 OK`):
```json
{
  "user_id": "user_a1b2c3d4",
  "name": "Sunny Raj (Updated)",
  "role": "superadmin",
  "is_active": true
}
```

---

### `DELETE /api/v1/users/{user_id}`
Soft-deactivates or deletes a user.

**Response** (`200 OK`):
```json
{
  "status": "deleted",
  "user_id": "user_a1b2c3d4"
}
```

---

## 2. Conversation API

### `POST /api/v1/conversations`
Creates a new conversation session. Validates `user_payload.user_id` if provided.

**Request Body**:
```json
{
  "title": "Healthcare Research",
  "agent_name": "ResearchAgent",
  "user_payload": {
    "user_id": "user_a1b2c3d4",
    "user_name": "Sunny Raj",
    "email": "sunny@example.com",
    "role": "admin"
  }
}
```

**Response** (`201 Created`):
```json
{
  "id": "conv_6f3e359a",
  "conversation_id": "conv_6f3e359a",
  "session_id": "conv_6f3e359a",
  "title": "Healthcare Research",
  "agent_name": "ResearchAgent",
  "created_at": "2026-08-05T08:00:00Z",
  "status": "active",
  "user_payload": {
    "user_id": "user_a1b2c3d4"
  }
}
```

---

### `GET /api/v1/conversations`
Returns all stored conversation sessions matching frontend expectations.

**Response** (`200 OK`):
```json
[
  {
    "id": "conv_6f3e359a",
    "conversation_id": "conv_6f3e359a",
    "session_id": "conv_6f3e359a",
    "title": "Healthcare Research",
    "agent_name": "ResearchAgent",
    "created_at": "2026-08-05T08:00:00Z",
    "status": "active",
    "metadata": {
      "title": "Healthcare Research",
      "agent_name": "ResearchAgent"
    },
    "user_payload": {
      "user_id": "user_a1b2c3d4"
    }
  }
]
```

---

### `GET /api/v1/conversations/user/{user_id}`
Returns all conversations associated with a specific user ID.

**Response** (`200 OK`):
```json
[
  {
    "id": "conv_6f3e359a",
    "title": "Healthcare Research",
    "agent_name": "ResearchAgent",
    "created_at": "2026-08-05T08:00:00Z",
    "status": "active"
  }
]
```

---

### `GET /api/v1/conversations/{conversation_id}/events`
Returns full historical event logs for a conversation (useful after page refresh or stream disconnect).

**Response** (`200 OK`):
```json
[
  {
    "event_id": "evt_started_1",
    "event_type": "agent_started",
    "status": "running",
    "payload": { "agent_name": "ResearchAgent" }
  },
  {
    "event_id": "evt_response_1",
    "event_type": "agent_response",
    "status": "completed",
    "payload": { "content": "Python is a high-level programming language." }
  }
]
```

---

### `DELETE /api/v1/conversations/{conversation_id}`
Deletes a conversation session and all its stored event history.

**Response** (`200 OK`):
```json
{
  "status": "deleted",
  "conversation_id": "conv_6f3e359a"
}
```

---

## 3. Streaming Chat & Event API

### `GET /api/v1/conversations/{conversation_id}/stream`
Opens a persistent Server-Sent Events (SSE) stream for real-time agent output.

**URL Parameters**:
- `agent_name` (optional): Agent configuration name (default: `ResearchAgent`).
- `message` or `prompt` (optional): Initial message to seed into the stream.

**Header**: `Accept: text/event-stream`

---

### `POST /api/v1/chat/stream`
Enqueues a user message into the active conversation queue listening on the SSE stream.

**Request Body**:
```json
{
  "conversation_id": "conv_6f3e359a",
  "message": "What is the weather in Delhi?",
  "agent_name": "ResearchAgent",
  "user_payload": {
    "user_id": "user_a1b2c3d4",
    "user_name": "Sunny Raj",
    "email": "sunny@example.com",
    "role": "admin"
  }
}
```

**Response** (`200 OK`):
```json
{
  "status": "queued",
  "conversation_id": "conv_6f3e359a",
  "message": "What is the weather in Delhi?"
}
```

---

## 4. Human-In-The-Loop (HITL) Authorization API

### `GET /api/v1/hitl/requests`
Lists all currently pending HITL approval requests.

**Response** (`200 OK`):
```json
[
  {
    "request_id": "req_ab86e166",
    "tool_name": "web_search",
    "args": { "query": "weather in delhi" },
    "resolved": false,
    "approved": false
  }
]
```

---

### `POST /api/v1/hitl/approve`
Approves or rejects a tool execution request. Accepts flexible formats (`approved: true/false`, or string responses like `"yes"`, `"true"`, `"allow"`).

**Request Body Options**:

*Option A (Boolean)*:
```json
{
  "request_id": "req_ab86e166",
  "approved": true
}
```

*Option B (UI Response Object)*:
```json
{
  "hitl_id": "req_ab86e166",
  "response": {
    "response": "yes\n"
  }
}
```

**Response** (`200 OK`):
```json
{
  "status": "resolved",
  "approved": true,
  "request_id": "req_ab86e166"
}
```

---

## 5. Slash Commands Reference

You can send slash commands in `message` via `POST /api/v1/chat/stream`:

| Command | Usage | Description |
|---|---|---|
| `/tools` | `/tools` | Returns a list of all currently available agent tools. |
| `/agent` | `/agent research_agent <message>` | Temporarily executes a single turn using `research_agent` without altering the default conversation agent. |
| `/agents` | `/agents` or `/agents <agent_name> <message>` | Lists active agents, or routes execution to the specified agent. |

---

## 6. SSE Event Schema Specifications

All events emitted over `GET /conversations/{id}/stream` share a unified JSON structure:

```typescript
interface SSEEventEnvelope {
  event_id: string;
  session_id: string;
  conversation_id: string;
  run_id: string;
  event_type: "agent_thinking" | "agent_response" | "hitl_request" | "tool_started" | "tool_completed" | "agent_finished";
  status: "running" | "waiting_hitl" | "completed" | "failed";
  payload: Record<string, any>;
  timestamp: string;
}
```

### Stream Event Payloads

1. **`agent_thinking`** (Scratchpad / reasoning steps):
   ```json
   {
     "event_type": "agent_thinking",
     "status": "running",
     "payload": { "text": "Scanning search engine results..." }
   }
   ```
   *UI Rendering*: Purple italic Agent Thinking Block.

2. **`agent_response`** (Final text output to user):
   ```json
   {
     "event_type": "agent_response",
     "status": "completed",
     "payload": { "content": "Python is a high-level programming language." }
   }
   ```
   *UI Rendering*: Main indigo Agent Answer Block.

3. **`hitl_request`** (Tool approval prompt):
   ```json
   {
     "event_type": "hitl_request",
     "status": "waiting_hitl",
     "payload": {
       "hitl_id": "req_ab86e166",
       "prompt": "Authorize execution of tool web_search with parameters: {'query': 'weather in delhi'}"
     }
   }
   ```
   *UI Rendering*: HITL Modal / Interactive Prompt.
