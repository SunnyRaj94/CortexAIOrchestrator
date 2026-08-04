import { Conversation, TelemetryEvent } from './types';
import { initialConversations, generateMockEvents } from './mockData';

// Helper to determine if we should use mock services
const getBaseUrl = (): string => {
  const url = window.ENV?.API_BASE_URL || 'mock';
  return url.endsWith('/') ? url.slice(0, -1) : url;
};

const isMock = (): boolean => {
  return getBaseUrl() === 'mock';
};

// In-memory mock database state for conversation persistence during development
let mockConversations: Conversation[] = [...initialConversations];
const mockHitlResponses: Record<string, any> = {};

// Helper to generate UUIDs
const uuid = () => Math.random().toString(36).substring(2, 15);

export const api = {
  getConversations: async (): Promise<Conversation[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations`);
      if (!response.ok) throw new Error('Failed to fetch conversations');
      return response.json();
    }
    // Mock simulation delay
    await new Promise((resolve) => setTimeout(resolve, 300));
    return [...mockConversations];
  },

  createConversation: async (title: string): Promise<Conversation> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title }),
      });
      if (!response.ok) throw new Error('Failed to create conversation');
      return response.json();
    }
    await new Promise((resolve) => setTimeout(resolve, 300));
    const newConv: Conversation = {
      id: `cnv_${uuid()}`,
      title: title || 'New Conversation',
      created_at: new Date().toISOString(),
    };
    mockConversations = [newConv, ...mockConversations];
    return newConv;
  },

  deleteConversation: async (id: string): Promise<void> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations/${id}`, {
        method: 'DELETE',
      });
      if (!response.ok) throw new Error('Failed to delete conversation');
      return;
    }
    await new Promise((resolve) => setTimeout(resolve, 200));
    mockConversations = mockConversations.filter((c) => c.id !== id);
  },

  submitHitlResponse: async (hitlId: string, response: any): Promise<void> => {
    if (!isMock()) {
      const fetchResponse = await fetch(`${getBaseUrl()}/api/v1/hitl`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ hitl_id: hitlId, response }),
      });
      if (!fetchResponse.ok) throw new Error('Failed to submit HITL response');
      return;
    }
    await new Promise((resolve) => setTimeout(resolve, 400));
    mockHitlResponses[hitlId] = response;
  },

  getConversationEvents: async (conversationId: string): Promise<TelemetryEvent[]> => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/conversations/${conversationId}/events`);
      if (!response.ok) throw new Error('Failed to fetch events');
      return response.json();
    }
    await new Promise((resolve) => setTimeout(resolve, 250));
    const matchedResponse = Object.keys(mockHitlResponses).find((key) =>
      generateMockEvents(conversationId).some(
        (e) => e.event_type === 'hitl_request' && e.payload.hitl_id === key
      )
    );
    const hitlResponse = matchedResponse
      ? { hitl_id: matchedResponse, response: mockHitlResponses[matchedResponse] }
      : undefined;

    return generateMockEvents(conversationId, hitlResponse);
  },

  /**
   * Streams telemetry events for a conversation.
   * In a real connection, opens an EventSource/SSE connection.
   * In mock mode, pushes events sequentially with adjustable timeout intervals.
   */
  streamConversationEvents: (
    conversationId: string,
    onEvent: (event: TelemetryEvent) => void,
    onComplete?: () => void
  ): (() => void) => {
    if (!isMock()) {
      const controller = new AbortController();
      const eventSource = new EventSource(`${getBaseUrl()}/api/v1/conversations/${conversationId}/stream`);

      eventSource.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data);
          onEvent(parsed);
        } catch (e) {
          console.error('Failed to parse streaming SSE event:', e);
        }
      };

      eventSource.onerror = (err) => {
        console.error('SSE Error:', err);
        eventSource.close();
        if (onComplete) onComplete();
      };

      return () => {
        eventSource.close();
        controller.abort();
      };
    }

    // --- Mock Simulation ---
    const matchedResponseKey = Object.keys(mockHitlResponses).find((key) =>
      generateMockEvents(conversationId).some(
        (e) => e.event_type === 'hitl_request' && e.payload.hitl_id === key
      )
    );
    const hitlResponse = matchedResponseKey
      ? { hitl_id: matchedResponseKey, response: mockHitlResponses[matchedResponseKey] }
      : undefined;

    const allEvents = generateMockEvents(conversationId, hitlResponse);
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

      // Adjust latency based on event types for high realism (e.g. thinking takes longer)
      let nextDelay = 800;
      if (event.event_type === 'agent_thinking') nextDelay = 1500;
      if (event.event_type === 'tool_started') nextDelay = 1000;
      if (event.event_type === 'hitl_request') {
        // Stop streaming and wait for HITL interaction
        if (onComplete) onComplete();
        return;
      }

      timeoutId = setTimeout(scheduleNext, nextDelay);
    };

    // Begin stream
    timeoutId = setTimeout(scheduleNext, 200);

    // Return cleanup function to cancel simulation
    return () => {
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
    };
  },
};
export type ApiClient = typeof api;
