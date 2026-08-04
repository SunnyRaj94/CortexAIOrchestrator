export interface Conversation {
  id: string;
  title: string;
  created_at: string;
}

export type AgentStatus = 'idle' | 'running' | 'waiting_hitl' | 'completed' | 'failed';

export type EventType =
  | 'user_message'
  | 'agent_message'
  | 'agent_thinking'
  | 'tool_started'
  | 'tool_completed'
  | 'tool_failed'
  | 'hitl_request'
  | 'hitl_response';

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

export interface UserMessagePayload {
  content: string;
  role: 'user';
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
