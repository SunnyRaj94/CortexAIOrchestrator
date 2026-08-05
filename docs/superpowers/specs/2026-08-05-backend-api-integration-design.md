# 🚀 Agent Studio Backend API Integration & Login Screen Design

**Date**: 2026-08-05  
**Topic**: Agent Studio Backend API Integration, Login Screen, and Unit Test Suite  
**Status**: Approved  

---

## 🎯 Overview
This design covers the integration of the updated **Agent Studio Backend API v1** into the React/Vite frontend application (`AgentStudioUI`). It adds user identity management, a Login Screen, full coverage of all 20 backend REST/SSE endpoints, and a Vitest unit test suite to test every API service function.

---

## 🏗️ Architecture & Data Models

### 1. User Schema (`UserPayload` & `User`)
Defined in `src/services/types.ts`:

```typescript
export interface UserPayload {
  user_id?: string;
  user_name?: string;
  tenant_id?: string;
  org_id?: string;
  email?: string;
  role?: string;
  extra?: Record<string, any>;
}

export interface User {
  user_id: string;
  user_name: string;
  email: string;
  tenant_id?: string;
  org_id?: string;
  role?: string;
  extra?: Record<string, any>;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}
```

### 2. User State Management (`src/store/userStore.ts`)
A Zustand store managing user authentication and active user session context:
- `currentUser`: `UserPayload | null`
- `users`: `User[]`
- `isLoggedIn`: `boolean`
- `loginOrRegister(userName: string, email: string, role?: string)`: Checks existing users or registers via `POST /api/v1/users`.
- `switchUser(userId: string)`: Switches current active user session.
- `logout()`: Clears active user session.

### 3. Login Screen Component (`src/components/LoginScreen.tsx`)
- Displayed when no active user is logged in.
- UI elements:
  - Form to enter User Name, Email, and Role selection.
  - Quick-select list of active registered users fetched from `GET /api/v1/users`.
  - Persists logged-in user in `localStorage`.

---

## 🔌 API Service Coverage (`src/services/api.ts`)

Implements dual-mode operation:
- **Real Backend**: `API_BASE_URL` points to `http://localhost:8000/api/v1`
- **Mock Mode**: Fallback mock implementation when `API_BASE_URL` is set to `'mock'`

### Supported Endpoints (20 Total):
1. **Health Check**: `GET /api/v1/health`
2. **Register User**: `POST /api/v1/users`
3. **List Users**: `GET /api/v1/users`
4. **Get User by ID**: `GET /api/v1/users/{user_id}`
5. **Update User**: `PUT /api/v1/users/{user_id}`
6. **Delete User**: `DELETE /api/v1/users/{user_id}`
7. **Create Conversation**: `POST /api/v1/conversations` (passes `user_payload`, `agent_name`, `title`)
8. **List All Conversations**: `GET /api/v1/conversations`
9. **List User Conversations**: `GET /api/v1/conversations/user/{user_id}`
10. **Get Conversation Events**: `GET /api/v1/conversations/{session_id}/events`
11. **Delete Conversation**: `DELETE /api/v1/conversations/{session_id}`
12. **Stream Telemetry (SSE)**: `GET /api/v1/conversations/{conversation_id}/stream`
13. **Chat Stream Message**: `POST /api/v1/chat/stream`
14. **Push Conversation Message**: `POST /api/v1/conversations/{conversation_id}/messages`
15. **List Agents**: `GET /api/v1/agents`
16. **List Tools**: `GET /api/v1/tools`
17. **List HITL Requests**: `GET /api/v1/hitl/requests`
18. **Approve/Reject HITL Request**: `POST /api/v1/hitl/approve` (`{ request_id, approved }`)
19. **List MCP Servers**: `GET /api/v1/mcp/servers`
20. **Register MCP Server**: `POST /api/v1/mcp/servers`

---

## 🧪 Testing Architecture

### 1. Test Runner & Dependencies
- `vitest`, `@testing-library/react`, `happy-dom` (or `jsdom`).
- Test script added to `package.json`: `"test": "vitest run"`.

### 2. Test Coverage (`src/services/__tests__/api.test.ts`)
Comprehensive unit test file covering every API function:
- Health check
- User management CRUD
- Conversation creation, listing, user filtering, deletion
- SSE streaming helpers & follow-up chat messages
- Agents & Tools listing
- HITL request listing & approval (`approveHitlRequest`)
- MCP servers listing & registration

---

## 🎨 UI & Layout Updates
- **Top Navigation Bar / Header**: Shows active User Badge with avatar, role pill, and "Switch User / Logout" option.
- **Main View Guard**: If `currentUser` is null, renders `LoginScreen`. Once authenticated, renders the Agent Studio console.
- **HITL approval modal/panel**: Updated to pass `{ request_id, approved }` payload.
