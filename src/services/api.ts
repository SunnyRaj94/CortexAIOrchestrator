import {
  Conversation,
  TelemetryEvent,
  User,
  UserPayload,
  AgentInfo,
  ToolInfo,
  HitlRequestItem,
  McpServerInfo,
} from './types';
import { initialConversations, generateMockEvents } from './mockData';

const getBaseUrl = (): string => {
  const url = (typeof window !== 'undefined' && (window as any).ENV?.API_BASE_URL) || 'mock';
  return url.endsWith('/') ? url.slice(0, -1) : url;
};

const isMock = (): boolean => {
  return getBaseUrl() === 'mock';
};

// In-memory mock databases
let mockConversations: Conversation[] = [...initialConversations];
let mockUsers: User[] = [
  {
    user_id: 'user_6f1c9652',
    user_name: 'Sunny Raj',
    email: 'sunny@example.com',
    tenant_id: 'tenant_acme',
    org_id: 'org_engineering',
    role: 'admin',
    extra: { theme: 'dark' },
    is_active: true,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  },
  {
    user_id: 'user_8a9b2c3d',
    user_name: 'Alex Rivera',
    email: 'alex@example.com',
    tenant_id: 'tenant_acme',
    org_id: 'org_engineering',
    role: 'user',
    extra: {},
    is_active: true,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  },
];
const mockHitlResponses: Record<string, any> = {};
let mockMcpServers: McpServerInfo[] = [
  {
    server_name: 'filesystem_mcp',
    command: 'npx',
    args: ['-y', '@modelcontextprotocol/server-filesystem', './workspace'],
    status: 'running',
  },
];

const uuid = () => Math.random().toString(36).substring(2, 15);

export const api = {
  // 1. Health Check
  checkHealth: async () => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/health`);
      if (!response.ok) throw new Error('Health check failed');
      return response.json();
    }
    return {
      status: 'healthy',
      environment: 'local',
      database_path: 'data/agent_studio.db',
      pid: 12345,
    };
  },

  // 2. User Management: POST /api/v1/users
  registerUser: async (payload: {
    user_name: string;
    email: string;
    tenant_id?: string;
    org_id?: string;
    role?: string;
    extra?: Record<string, any>;
  }): Promise<User> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/users`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error('Failed to register user');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 100));
    const existing = mockUsers.find((u) => u.email === payload.email && u.is_active);
    if (existing) {
      return existing;
    }
    const newUser: User = {
      user_id: `user_${uuid()}`,
      user_name: payload.user_name,
      email: payload.email,
      tenant_id: payload.tenant_id || 'tenant_default',
      org_id: payload.org_id,
      role: payload.role || 'user',
      extra: payload.extra || {},
      is_active: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    mockUsers.unshift(newUser);
    return newUser;
  },

  // GET /api/v1/users
  getUsers: async (tenantId?: string, includeInactive = false): Promise<User[]> => {
    if (!isMock()) {
      const query = new URLSearchParams();
      if (tenantId) query.set('tenant_id', tenantId);
      if (includeInactive) query.set('include_inactive', 'true');
      const response = await fetch(`${getBaseUrl()}/api/v1/users?${query.toString()}`);
      if (!response.ok) throw new Error('Failed to fetch users');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return mockUsers.filter((u) => (includeInactive ? true : u.is_active));
  },

  // GET /api/v1/users/{user_id}
  getUserById: async (userId: string): Promise<User> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/users/${userId}`);
      if (!response.ok) throw new Error('User not found');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    const user = mockUsers.find((u) => u.user_id === userId);
    if (!user) throw new Error('User not found');
    return user;
  },

  // PUT /api/v1/users/{user_id}
  updateUser: async (userId: string, payload: Partial<User>): Promise<User> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/users/${userId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error('Failed to update user');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    const index = mockUsers.findIndex((u) => u.user_id === userId);
    if (index === -1) throw new Error('User not found');
    mockUsers[index] = {
      ...mockUsers[index],
      ...payload,
      updated_at: new Date().toISOString(),
    };
    return mockUsers[index];
  },

  // DELETE /api/v1/users/{user_id}
  deleteUser: async (userId: string): Promise<{ status: string; user_id: string }> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/users/${userId}`, {
        method: 'DELETE',
      });
      if (!response.ok) throw new Error('Failed to delete user');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    const user = mockUsers.find((u) => u.user_id === userId);
    if (user) user.is_active = false;
    return { status: 'deleted', user_id: userId };
  },

  // 3. Conversations Management: POST /api/v1/conversations
  createConversation: async (
    title: string,
    agentName: string = 'ResearchAgent',
    userPayload?: UserPayload
  ): Promise<Conversation> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, agent_name: agentName, user_payload: userPayload }),
      });
      if (!response.ok) throw new Error('Failed to create conversation');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 100));
    const newConv: Conversation = {
      id: `conv_${uuid()}`,
      conversation_id: `conv_${uuid()}`,
      session_id: `conv_${uuid()}`,
      title: title || 'New Conversation',
      agent_name: agentName,
      user_payload: userPayload,
      created_at: new Date().toISOString(),
      status: 'created',
    };
    mockConversations.unshift(newConv);
    return newConv;
  },

  // GET /api/v1/conversations
  getConversations: async (): Promise<Conversation[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations`);
      if (!response.ok) throw new Error('Failed to fetch conversations');
      const rawData = await response.json();
      const list = Array.isArray(rawData) ? rawData : (rawData?.conversations || rawData?.items || []);
      return list.map((item: any) => ({
        ...item,
        id: item.id || item.conversation_id || item.session_id,
        title: item.title || item.name || item.conversation_name || item.id || item.conversation_id || 'Untitled Conversation'
      }));
    }
    await new Promise((res) => setTimeout(res, 50));
    return [...mockConversations];
  },

  // GET /api/v1/conversations/user/{user_id}
  getUserConversations: async (userId: string, tenantId?: string): Promise<Conversation[]> => {
    if (!isMock()) {
      const query = tenantId ? `?tenant_id=${tenantId}` : '';
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations/user/${userId}${query}`);
      if (!response.ok) throw new Error('Failed to fetch user conversations');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return mockConversations.filter(
      (c) => !c.user_payload?.user_id || c.user_payload?.user_id === userId
    );
  },

  // GET /api/v1/conversations/{session_id}/events
  getConversationEvents: async (sessionId: string): Promise<TelemetryEvent[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations/${sessionId}/events`);
      if (!response.ok) throw new Error('Failed to fetch events');
      const data = await response.json();
      const list = Array.isArray(data) ? data : (data?.events || data?.items || data?.data || []);
      return list;
    }
    await new Promise((res) => setTimeout(res, 50));
    const matchedResponse = Object.keys(mockHitlResponses).find((key) =>
      generateMockEvents(sessionId).some(
        (e) => e.event_type === 'hitl_request' && e.payload.hitl_id === key
      )
    );
    const hitlResponse = matchedResponse
      ? { hitl_id: matchedResponse, response: mockHitlResponses[matchedResponse] }
      : undefined;

    return generateMockEvents(sessionId, hitlResponse);
  },

  // DELETE /api/v1/conversations/{session_id}
  deleteConversation: async (sessionId: string): Promise<void> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations/${sessionId}`, {
        method: 'DELETE',
      });
      if (!response.ok) throw new Error('Failed to delete conversation');
      return;
    }
    await new Promise((res) => setTimeout(res, 50));
    mockConversations = mockConversations.filter((c) => c.id !== sessionId && c.session_id !== sessionId);
  },

  // Upload File: POST /api/v1/files/upload
  uploadFile: async (file: File, conversationId?: string): Promise<{ id: string; name: string; size: string }> => {
    if (isMock()) {
      await new Promise((res) => setTimeout(res, 400));
      return {
        id: `file_${Math.random().toString(36).substring(2, 9)}`,
        name: file.name,
        size: `${(file.size / 1024).toFixed(1)} KB`,
      };
    }
    const formData = new FormData();
    formData.append('file', file);
    if (conversationId) {
      formData.append('conversation_id', conversationId);
    }
    const response = await fetch(`${getBaseUrl()}/api/v1/files/upload`, {
      method: 'POST',
      body: formData,
    });
    if (!response.ok) throw new Error('File upload failed');
    return response.json();
  },

  // 4. Chat & Streaming (SSE): POST /api/v1/chat/stream
  sendMessage: async (
    conversationId: string,
    message: string,
    agentName: string = 'ResearchAgent',
    userPayload?: UserPayload,
    fileIds?: string[]
  ): Promise<void> => {
    await api.sendStreamMessage(conversationId, message, agentName, userPayload, fileIds);
  },

  sendStreamMessage: async (
    conversationId: string,
    message: string,
    agentName: string = 'ResearchAgent',
    userPayload?: UserPayload,
    fileIds?: string[]
  ): Promise<{ status: string; conversation_id: string }> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          conversation_id: conversationId,
          message,
          agent_name: agentName,
          user_payload: userPayload,
          file_ids: fileIds,
        }),
      });
      if (!response.ok) throw new Error('Failed to send stream message');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return { status: 'queued', conversation_id: conversationId };
  },

  // POST /api/v1/conversations/{conversation_id}/messages
  postConversationMessage: async (
    conversationId: string,
    message: string,
    userPayload?: UserPayload
  ): Promise<{ status: string }> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations/${conversationId}/messages`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, user_payload: userPayload }),
      });
      if (!response.ok) throw new Error('Failed to push message');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return { status: 'queued' };
  },

  // GET /api/v1/conversations/{conversation_id}/stream (SSE Subscriber)
  streamConversationEvents: (
    conversationId: string,
    onEvent: (event: TelemetryEvent) => void,
    onComplete?: () => void,
    prompt?: string,
    agentName: string = 'ResearchAgent'
  ): (() => void) => {
    if (!isMock()) {
      const params = new URLSearchParams();
      if (prompt) params.set('prompt', prompt);
      params.set('agent_name', agentName);
      const url = `${getBaseUrl()}/api/v1/conversations/${conversationId}/stream?${params.toString()}`;
      const eventSource = new EventSource(url);

      const handleRawData = (dataStr: string) => {
        try {
          const parsed = JSON.parse(dataStr);
          onEvent(parsed);
          if (parsed.event_type === 'agent_finished') {
            if (onComplete) onComplete();
          }
        } catch (e) {
          console.error('Failed to parse SSE event:', e, dataStr);
        }
      };

      eventSource.onmessage = (event) => handleRawData(event.data);

      const knownEvents = [
        'agent_started',
        'user_message',
        'agent_message',
        'agent_thinking',
        'tool_started',
        'tool_completed',
        'tool_failed',
        'hitl_request',
        'hitl_response',
        'agent_finished',
        'exception',
      ];
      knownEvents.forEach((evtType) => {
        eventSource.addEventListener(evtType, (event: MessageEvent) => {
          handleRawData(event.data);
        });
      });

      eventSource.onerror = (err) => {
        console.error('SSE Connection Error:', err);
        eventSource.close();
        if (onComplete) onComplete();
      };

      return () => {
        eventSource.close();
      };
    }

    // Mock mode SSE Simulation
    let allEvents: TelemetryEvent[];

    if (prompt) {
      const runId = `run_${Math.random().toString(36).substring(2, 9)}`;
      const baseTime = new Date().getTime();
      allEvents = [
        {
          event_id: `evt_think_${Math.random().toString(36).substring(2, 9)}`,
          session_id: 'ses_interactive',
          conversation_id: conversationId,
          run_id: runId,
          timestamp: new Date(baseTime + 1000).toISOString(),
          event_type: 'agent_thinking',
          status: 'running',
          payload: { text: `Analyzing request: "${prompt}" and gathering workspace context.` },
        },
        {
          event_id: `evt_tool_start_${Math.random().toString(36).substring(2, 9)}`,
          session_id: 'ses_interactive',
          conversation_id: conversationId,
          run_id: runId,
          timestamp: new Date(baseTime + 2000).toISOString(),
          event_type: 'tool_started',
          status: 'running',
          payload: { tool_name: 'search_context', input: { query: prompt } },
        },
        {
          event_id: `evt_tool_done_${Math.random().toString(36).substring(2, 9)}`,
          session_id: 'ses_interactive',
          conversation_id: conversationId,
          run_id: runId,
          timestamp: new Date(baseTime + 3000).toISOString(),
          event_type: 'tool_completed',
          status: 'running',
          payload: {
            tool_name: 'search_context',
            input: { query: prompt },
            output: `Found 3 matching references for "${prompt}" in project workspace.`,
            duration_ms: 650,
          },
        },
        {
          event_id: `evt_agent_res_${Math.random().toString(36).substring(2, 9)}`,
          session_id: 'ses_interactive',
          conversation_id: conversationId,
          run_id: runId,
          timestamp: new Date(baseTime + 4000).toISOString(),
          event_type: 'agent_message',
          status: 'completed',
          payload: {
            role: 'agent',
            content: `I have processed your request: **"${prompt}"**.\n\nAll actions completed successfully and verified. How else can I assist with your workflow?`,
          },
        },
        {
          event_id: `evt_finished_${Math.random().toString(36).substring(2, 9)}`,
          session_id: 'ses_interactive',
          conversation_id: conversationId,
          run_id: runId,
          timestamp: new Date(baseTime + 4500).toISOString(),
          event_type: 'agent_finished',
          status: 'completed',
          payload: {},
        },
      ];
    } else {
      const matchedResponseKey = Object.keys(mockHitlResponses).find((key) =>
        generateMockEvents(conversationId).some(
          (e) => e.event_type === 'hitl_request' && e.payload.hitl_id === key
        )
      );
      const hitlResponse = matchedResponseKey
        ? { hitl_id: matchedResponseKey, response: mockHitlResponses[matchedResponseKey] }
        : undefined;

      allEvents = generateMockEvents(conversationId, hitlResponse);
    }

    let index = 0;
    let timeoutId: any = null;

    const scheduleNext = () => {
      if (index >= allEvents.length) {
        if (onComplete) onComplete();
        return;
      }

      const event = allEvents[index];
      onEvent(event);
      index++;

      let nextDelay = 300;
      if (event.event_type === 'agent_thinking') nextDelay = 500;
      if (event.event_type === 'tool_started') nextDelay = 400;
      if (event.event_type === 'hitl_request') {
        if (onComplete) onComplete();
        return;
      }

      timeoutId = setTimeout(scheduleNext, nextDelay);
    };

    timeoutId = setTimeout(scheduleNext, 100);

    return () => {
      if (timeoutId) clearTimeout(timeoutId);
    };
  },

  // 5. Agents Introspection: GET /api/v1/agents
  getAgents: async (): Promise<AgentInfo[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/agents`);
      if (!response.ok) throw new Error('Failed to fetch agents');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return [
      {
        name: 'ResearchAgent',
        description: 'Responsible for search, technical web browsing, and information synthesis.',
        model: {
          provider: 'openai',
          model_id: 'gemma-4-e4b',
          temperature: 0.1,
        },
        sandbox: {
          max_execution_time_seconds: 120,
          max_tool_iterations: 10,
        },
      },
      {
        name: 'CodeAgent',
        description: 'Specialized agent for code analysis, refactoring, and test execution.',
        model: {
          provider: 'openai',
          model_id: 'gpt-4o',
          temperature: 0.2,
        },
        sandbox: {
          max_execution_time_seconds: 300,
          max_tool_iterations: 20,
        },
      },
    ];
  },

  // GET /api/v1/tools
  getTools: async (): Promise<ToolInfo[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/tools`);
      if (!response.ok) throw new Error('Failed to fetch tools');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return [
      { name: 'execute_sql', description: 'Executes SQL query on configured database.' },
      { name: 'web_search', description: 'Performs live web search for recent information.' },
      { name: 'file_read', description: 'Reads local workspace files.' },
    ];
  },

  // 6. HITL: GET /api/v1/hitl/requests
  getHitlRequests: async (): Promise<HitlRequestItem[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/hitl/requests`);
      if (!response.ok) throw new Error('Failed to fetch HITL requests');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return [
      {
        request_id: 'req_123456',
        prompt: 'Approve execution of DROP TABLE customers on production?',
        tool_name: 'execute_sql',
        args: { query: 'DROP TABLE customers;' },
        created_at: new Date().toISOString(),
      },
    ];
  },

  // POST /api/v1/hitl/approve
  approveHitlRequest: async (
    requestId: string,
    approved: boolean
  ): Promise<{ status: string; approved: boolean }> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/hitl/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ request_id: requestId, approved }),
      });
      if (!response.ok) throw new Error('Failed to submit HITL approval');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    mockHitlResponses[requestId] = { approved };
    return { status: 'resolved', approved };
  },

  // Legacy HITL backward compatibility helper
  submitHitlResponse: async (hitlId: string, response: any): Promise<void> => {
    await api.approveHitlRequest(hitlId, Boolean(response?.approved ?? true));
  },

  // 7. MCP Servers: GET /api/v1/mcp/servers
  getMcpServers: async (): Promise<McpServerInfo[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/mcp/servers`);
      if (!response.ok) throw new Error('Failed to fetch MCP servers');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    return [...mockMcpServers];
  },

  // POST /api/v1/mcp/servers
  registerMcpServer: async (payload: {
    server_name: string;
    command: string;
    args: string[];
    env?: Record<string, string>;
  }): Promise<McpServerInfo> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/mcp/servers`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error('Failed to register MCP server');
      return response.json();
    }
    await new Promise((res) => setTimeout(res, 50));
    const newServer: McpServerInfo = {
      server_name: payload.server_name,
      command: payload.command,
      args: payload.args,
      env: payload.env,
      status: 'running',
    };
    mockMcpServers.push(newServer);
    return newServer;
  },

  // 8. Global Logging API: POST /api/v1/logs
  appendLog: async (logPayload: { timestamp: string; level: string; message: string; meta?: any }): Promise<{ success: boolean; path: string }> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/logs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(logPayload),
      });
      if (!response.ok) throw new Error('Failed to append log');
      return response.json();
    }
    const logLine = `[${logPayload.timestamp}] [${logPayload.level.toUpperCase()}] ${logPayload.message} ${logPayload.meta ? JSON.stringify(logPayload.meta) : ''}\n`;
    try {
      if (typeof localStorage !== 'undefined') {
        const existing = localStorage.getItem('agent_studio_logfile') || '';
        localStorage.setItem('agent_studio_logfile', existing + logLine);
      }
    } catch (e) {
      // Fallback
    }
    return { success: true, path: (typeof window !== 'undefined' && (window as any).ENV?.LOG_FILE_PATH) || 'data/logs/logfile' };
  },
};

export type ApiClient = typeof api;
