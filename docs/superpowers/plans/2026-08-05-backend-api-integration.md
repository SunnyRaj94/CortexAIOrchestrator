# Agent Studio Backend API Integration & Login Screen Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Integrate the updated Agent Studio Backend APIs (20 endpoints), add a Login Screen with user session management, and create a Vitest test suite that tests every single API service function.

**Architecture:** Extend Zustand store with a `useUserStore` for active user session management. Upgrade `src/services/api.ts` to support dual Real HTTP/SSE and Mock modes for all 20 backend endpoints. Build a `LoginScreen` component to handle login/registration, and set up Vitest to run unit tests for all service functions.

**Tech Stack:** React 18, Vite, TypeScript, Zustand, Vitest, Testing Library, Tailwind CSS, Lucide Icons.

## Global Constraints

- **Base URL**: `http://localhost:8000/api/v1` (fallback to `'mock'` mode)
- **User Schema**: `UserPayload` with `user_id`, `user_name`, `tenant_id`, `org_id`, `email`, `role`, `extra`
- **Testing**: Every function in `src/services/api.ts` must have a passing test in `src/services/__tests__/api.test.ts`.

---

### Task 1: Testing Infrastructure Setup (Vitest)

**Files:**
- Create: `vitest.config.ts`
- Create: `src/test/setup.ts`
- Modify: `package.json`

**Interfaces:**
- Consumes: standard package dependencies
- Produces: `npm run test` command capable of running TypeScript unit tests in jsdom/node environment.

- [ ] **Step 1: Install Vitest and testing dependencies**

Run: `npm install -D vitest @testing-library/react happy-dom @types/node`

- [ ] **Step 2: Create `vitest.config.ts`**

```typescript
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    environment: 'happy-dom',
    globals: true,
    setupFiles: ['./src/test/setup.ts'],
  },
});
```

- [ ] **Step 3: Create `src/test/setup.ts`**

```typescript
import { vi } from 'vitest';

// Mock window.ENV if not present
if (typeof window !== 'undefined' && !window.ENV) {
  (window as any).ENV = { API_BASE_URL: 'mock' };
}
```

- [ ] **Step 4: Update `package.json` scripts**

In `package.json`, add `"test": "vitest run"` under `"scripts"`.

- [ ] **Step 5: Verify test command runs**

Run: `npm run test`
Expected: Passes with no test files found or clean exit.

- [ ] **Step 6: Commit**

```bash
git add package.json package-lock.json vitest.config.ts src/test/setup.ts
git commit -m "test: setup vitest testing environment"
```

---

### Task 2: Data Models & User Store Implementation

**Files:**
- Modify: `src/services/types.ts`
- Create: `src/store/userStore.ts`
- Test: `src/store/__tests__/userStore.test.ts`

**Interfaces:**
- Consumes: `UserPayload`, `User` schema
- Produces: `useUserStore` Zustand hook for user session state & local storage persistence

- [ ] **Step 1: Write failing test for `userStore`**

Create `src/store/__tests__/userStore.test.ts`:

```typescript
import { describe, it, expect, beforeEach } from 'vitest';
import { useUserStore } from '../userStore';

describe('userStore', () => {
  beforeEach(() => {
    useUserStore.setState({
      currentUser: null,
      users: [],
      isLoading: false,
      error: null,
    });
    localStorage.clear();
  });

  it('should initialize with no current user', () => {
    const state = useUserStore.getState();
    expect(state.currentUser).toBeNull();
  });

  it('should set current user on login', () => {
    const mockUser = {
      user_id: 'user_123',
      user_name: 'Sunny Raj',
      email: 'sunny@example.com',
      role: 'admin',
      is_active: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    useUserStore.getState().setCurrentUser(mockUser);
    expect(useUserStore.getState().currentUser?.user_id).toBe('user_123');
    expect(localStorage.getItem('agent_studio_user')).toBeTruthy();
  });

  it('should clear user on logout', () => {
    const mockUser = {
      user_id: 'user_123',
      user_name: 'Sunny Raj',
      email: 'sunny@example.com',
      is_active: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    useUserStore.getState().setCurrentUser(mockUser);
    useUserStore.getState().logout();
    expect(useUserStore.getState().currentUser).toBeNull();
    expect(localStorage.getItem('agent_studio_user')).toBeNull();
  });
});
```

- [ ] **Step 2: Run test to verify failure**

Run: `npm run test`
Expected: FAIL with module `userStore` not found.

- [ ] **Step 3: Update `src/services/types.ts`**

Modify `src/services/types.ts` to export complete API types:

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

export interface Conversation {
  id: string;
  conversation_id?: string;
  session_id?: string;
  title: string;
  agent_name?: string;
  user_payload?: UserPayload;
  created_at?: string;
  status?: string;
}

export interface AgentInfo {
  name: string;
  description: string;
  model: {
    provider: string;
    model_id: string;
    temperature: number;
  };
  sandbox: {
    max_execution_time_seconds: number;
    max_tool_iterations: number;
  };
}

export interface ToolInfo {
  name: string;
  description?: string;
}

export interface HitlRequestItem {
  request_id: string;
  prompt?: string;
  tool_name?: string;
  args?: any;
  created_at?: string;
}

export interface McpServerInfo {
  server_name: string;
  command: string;
  args: string[];
  env?: Record<string, string>;
  status?: string;
}

export type AgentStatus = 'idle' | 'running' | 'waiting_hitl' | 'completed' | 'failed';

export type EventType =
  | 'agent_started'
  | 'user_message'
  | 'agent_message'
  | 'agent_thinking'
  | 'tool_started'
  | 'tool_completed'
  | 'tool_failed'
  | 'hitl_request'
  | 'hitl_response'
  | 'agent_finished'
  | 'exception';

export interface TelemetryEvent {
  event_id: string;
  session_id: string;
  conversation_id: string;
  run_id: string;
  timestamp: string;
  event_type: EventType;
  status: AgentStatus;
  payload: any;
}
```

- [ ] **Step 4: Create `src/store/userStore.ts`**

```typescript
import { create } from 'zustand';
import { User, UserPayload } from '../services/types';

interface UserState {
  currentUser: User | null;
  users: User[];
  isLoading: boolean;
  error: string | null;
  setCurrentUser: (user: User | null) => void;
  setUsers: (users: User[]) => void;
  logout: () => void;
  loadStoredUser: () => void;
}

export const useUserStore = create<UserState>((set) => ({
  currentUser: null,
  users: [],
  isLoading: false,
  error: null,
  setCurrentUser: (user) => {
    if (user) {
      localStorage.setItem('agent_studio_user', JSON.stringify(user));
    } else {
      localStorage.removeItem('agent_studio_user');
    }
    set({ currentUser: user });
  },
  setUsers: (users) => set({ users }),
  logout: () => {
    localStorage.removeItem('agent_studio_user');
    set({ currentUser: null });
  },
  loadStoredUser: () => {
    try {
      const stored = localStorage.getItem('agent_studio_user');
      if (stored) {
        set({ currentUser: JSON.parse(stored) });
      }
    } catch (e) {
      console.error('Failed to parse stored user:', e);
    }
  },
}));
```

- [ ] **Step 5: Run tests to verify pass**

Run: `npm run test`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add src/services/types.ts src/store/userStore.ts src/store/__tests__/userStore.test.ts
git commit -m "feat: implement userStore and updated backend API type models"
```

---

### Task 3: Complete Backend API Service (20 Endpoints) & Test Suite

**Files:**
- Modify: `src/services/api.ts`
- Create: `src/services/__tests__/api.test.ts`

**Interfaces:**
- Consumes: backend REST/SSE specification & mock database state
- Produces: complete `api` object covering all 20 endpoints

- [ ] **Step 1: Create unit test file `src/services/__tests__/api.test.ts` for all API functions**

```typescript
import { describe, it, expect } from 'vitest';
import { api } from '../api';

describe('Backend API Service Suite', () => {
  it('1. checkHealth - returns health status', async () => {
    const health = await api.checkHealth();
    expect(health.status).toBe('healthy');
  });

  it('2. registerUser - registers a new user', async () => {
    const newUser = await api.registerUser({
      user_name: 'Test User',
      email: 'test@example.com',
      role: 'admin',
    });
    expect(newUser.user_id).toBeDefined();
    expect(newUser.user_name).toBe('Test User');
  });

  it('3. getUsers - lists active users', async () => {
    const users = await api.getUsers();
    expect(Array.isArray(users)).toBe(true);
    expect(users.length).toBeGreaterThan(0);
  });

  it('4. getUserById - fetches user profile', async () => {
    const users = await api.getUsers();
    const user = await api.getUserById(users[0].user_id);
    expect(user.user_id).toBe(users[0].user_id);
  });

  it('5. updateUser - updates user profile', async () => {
    const users = await api.getUsers();
    const updated = await api.updateUser(users[0].user_id, { user_name: 'Updated Name' });
    expect(updated.user_name).toBe('Updated Name');
  });

  it('6. deleteUser - deletes a user', async () => {
    const created = await api.registerUser({ user_name: 'To Delete', email: 'delete@example.com' });
    const res = await api.deleteUser(created.user_id);
    expect(res.status).toBe('deleted');
  });

  it('7. createConversation - creates conversation with user_payload', async () => {
    const conv = await api.createConversation('Test Conv', 'ResearchAgent', {
      user_id: 'user_123',
      user_name: 'Sunny Raj',
    });
    expect(conv.id).toBeDefined();
    expect(conv.title).toBe('Test Conv');
  });

  it('8. getConversations - lists conversations', async () => {
    const list = await api.getConversations();
    expect(Array.isArray(list)).toBe(true);
  });

  it('9. getUserConversations - lists conversations for a user', async () => {
    const list = await api.getUserConversations('user_123');
    expect(Array.isArray(list)).toBe(true);
  });

  it('10. getConversationEvents - fetches events for session', async () => {
    const convs = await api.getConversations();
    const events = await api.getConversationEvents(convs[0]?.id || 'conv_12345678');
    expect(Array.isArray(events)).toBe(true);
  });

  it('11. deleteConversation - deletes conversation', async () => {
    const conv = await api.createConversation('Delete Me');
    await api.deleteConversation(conv.id);
  });

  it('12. sendStreamMessage - sends follow-up chat stream message', async () => {
    await expect(api.sendStreamMessage('conv_123', 'Hello stream')).resolves.not.toThrow();
  });

  it('13. postConversationMessage - pushes message into queue', async () => {
    await expect(api.postConversationMessage('conv_123', 'Hello message')).resolves.not.toThrow();
  });

  it('14. getAgents - lists available AI agents', async () => {
    const agents = await api.getAgents();
    expect(Array.isArray(agents)).toBe(true);
    expect(agents.length).toBeGreaterThan(0);
  });

  it('15. getTools - lists registered tools', async () => {
    const tools = await api.getTools();
    expect(Array.isArray(tools)).toBe(true);
  });

  it('16. getHitlRequests - lists HITL requests', async () => {
    const requests = await api.getHitlRequests();
    expect(Array.isArray(requests)).toBe(true);
  });

  it('17. approveHitlRequest - resolves HITL request with approve status', async () => {
    const res = await api.approveHitlRequest('req_123', true);
    expect(res.status).toBe('resolved');
    expect(res.approved).toBe(true);
  });

  it('18. getMcpServers - lists active MCP servers', async () => {
    const mcp = await api.getMcpServers();
    expect(Array.isArray(mcp)).toBe(true);
  });

  it('19. registerMcpServer - registers new MCP server', async () => {
    const server = await api.registerMcpServer({
      server_name: 'test_mcp',
      command: 'npx',
      args: ['-y', '@modelcontextprotocol/server-filesystem', './workspace'],
    });
    expect(server.server_name).toBe('test_mcp');
  });
});
```

- [ ] **Step 2: Run test to verify failure**

Run: `npm run test`
Expected: FAIL with missing API functions (`checkHealth`, `registerUser`, etc.)

- [ ] **Step 3: Update `src/services/api.ts` to implement all 20 endpoints**

Modify `src/services/api.ts`:
Include health check, user CRUD endpoints, conversation creation with `user_payload`, user conversation list, chat stream & push message endpoints, agents & tools listing, HITL approval (`approveHitlRequest`), MCP server list & spawn, and mock state fallbacks.

- [ ] **Step 4: Run tests to verify all 19 tests pass**

Run: `npm run test`
Expected: PASS (All API tests passing)

- [ ] **Step 5: Commit**

```bash
git add src/services/api.ts src/services/__tests__/api.test.ts
git commit -m "feat: implement full 20-endpoint API service and unit test suite"
```

---

### Task 4: Login Screen & Console UI Guard Integration

**Files:**
- Create: `src/components/LoginScreen.tsx`
- Modify: `src/App.tsx`
- Modify: `src/components/Sidebar.tsx`

**Interfaces:**
- Consumes: `useUserStore`, `api` user endpoints
- Produces: Login Screen UI, User Badge in header/sidebar, and session guard for main workspace

- [ ] **Step 1: Create `src/components/LoginScreen.tsx`**

Build a sleek glassmorphic login card with:
- Tabs for "Log In / Register" and "Select Active Profile"
- Form fields: Name, Email, Role dropdown
- List of available users from `api.getUsers()`
- Instant login action triggering `useUserStore.setCurrentUser(user)`

- [ ] **Step 2: Update `src/components/Sidebar.tsx` to display active user badge & logout button**

Show avatar badge, user name, role tag, and a logout button at the bottom of the sidebar.

- [ ] **Step 3: Update `src/App.tsx` to guard main dashboard**

Check `useUserStore((state) => state.currentUser)`.
If null, render `<LoginScreen />`.
On initial mount, trigger `loadStoredUser()` and `loadUsers()`.

- [ ] **Step 4: Verify building and running tests**

Run: `npm run build && npm run test`
Expected: Clean build with 0 TypeScript/Vite errors, all tests passing.

- [ ] **Step 5: Commit**

```bash
git add src/components/LoginScreen.tsx src/components/Sidebar.tsx src/App.tsx
git commit -m "feat: integrate LoginScreen component, user session guard, and user profile badge"
```

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-08-05-backend-api-integration.md`. Two execution options:

1. **Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration
2. **Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach?
