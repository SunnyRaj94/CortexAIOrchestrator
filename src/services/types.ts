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
  | 'user_prompt'
  | 'agent_message'
  | 'agent_response'
  | 'assistant_message'
  | 'agent_thinking'
  | 'thinking'
  | 'reasoning'
  | 'tool_started'
  | 'tool_completed'
  | 'tool_failed'
  | 'tool_call'
  | 'tool_execution'
  | 'hitl_request'
  | 'hitl_prompt'
  | 'hitl_response'
  | 'agent_finished'
  | 'exception'
  | 'system_message'
  | 'clear_conversation'
  | (string & {});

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

export interface AttachedFile {
  id?: string;
  name: string;
  size: string;
  status: 'uploading' | 'ready' | 'error';
}

export interface UserMessagePayload {
  content: string;
  role: 'user';
  file_ids?: string[];
}

export interface AgentMessagePayload {
  content: string;
  role: 'agent';
}

export interface AgentThinkingPayload {
  text: string;
}

export interface ToolStartedPayload {
  tool_name: string;
  input: any;
}

export interface ToolCompletedPayload {
  tool_name: string;
  input: any;
  output: any;
  duration_ms?: number;
}

export interface ToolFailedPayload {
  tool_name: string;
  input: any;
  error: string;
  duration_ms?: number;
}

export interface HitlRequestPayload {
  hitl_id: string;
  prompt: string;
  options_schema?: {
    type: 'object';
    properties: Record<string, {
      type: string;
      description?: string;
      enum?: string[];
      default?: any;
    }>;
    required?: string[];
  };
  timeout?: number;
}

export interface HitlResponsePayload {
  hitl_id: string;
  response: any;
}
