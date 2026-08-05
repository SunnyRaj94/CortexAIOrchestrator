import { create } from 'zustand';
import { Conversation, TelemetryEvent } from '../services/types';
import { api } from '../services/api';

export type OverlayPanel = 'trace' | 'hitl' | 'inspector' | null;

interface AppState {
  // --- Conversations State ---
  conversations: Conversation[];
  activeConversationId: string | null;
  isLoadingConversations: boolean;
  apiError: string | null;

  // --- Telemetry Events State ---
  events: TelemetryEvent[];
  isLoadingEvents: boolean;
  isStreaming: boolean;
  selectedEventId: string | null;

  // --- UI Settings & Overlay Panels ---
  activeOverlayPanel: OverlayPanel;

  // --- Core API Actions ---
  fetchConversations: () => Promise<void>;
  createConversation: (title: string) => Promise<Conversation>;
  deleteConversation: (id: string) => Promise<void>;
  setActiveConversationId: (id: string | null) => void;
  loadStaticEvents: (id: string) => Promise<void>;
  addEvent: (event: TelemetryEvent) => void;
  setStreaming: (isStreaming: boolean) => void;
  setSelectedEventId: (eventId: string | null) => void;
  setActiveOverlayPanel: (panel: OverlayPanel) => void;
  submitHitlResponse: (hitlId: string, response: any) => Promise<void>;
}

function deduplicateEvents(eventsList: TelemetryEvent[]): TelemetryEvent[] {
  const result: TelemetryEvent[] = [];

  for (const evt of eventsList) {
    // 1. Check exact event_id match
    const existingIndex = result.findIndex((e) => e.event_id === evt.event_id);
    if (existingIndex !== -1) {
      result[existingIndex] = { ...result[existingIndex], ...evt };
      continue;
    }

    // 2. Check hitl_request duplication (by hitl_id, request_id, or prompt)
    if (evt.event_type === 'hitl_request') {
      const hitlId = evt.payload?.hitl_id || evt.payload?.request_id;
      const prompt = evt.payload?.prompt;
      const matchIndex = result.findIndex(
        (e) =>
          e.event_type === 'hitl_request' &&
          ((hitlId && (e.payload?.hitl_id === hitlId || e.payload?.request_id === hitlId)) ||
            (prompt && e.payload?.prompt === prompt))
      );
      if (matchIndex !== -1) {
        result[matchIndex] = { ...result[matchIndex], ...evt };
        continue;
      }
    }

    // 3. Check user_message duplication by content
    if (evt.event_type === 'user_message' && evt.payload?.content) {
      const matchIndex = result.findIndex(
        (e) => e.event_type === 'user_message' && e.payload?.content === evt.payload.content
      );
      if (matchIndex !== -1) {
        result[matchIndex] = { ...result[matchIndex], ...evt };
        continue;
      }
    }

    // 4. Check hitl_response duplication
    if (evt.event_type === 'hitl_response') {
      const hitlId = evt.payload?.hitl_id || evt.payload?.request_id;
      if (hitlId) {
        const matchIndex = result.findIndex(
          (e) =>
            e.event_type === 'hitl_response' &&
            (e.payload?.hitl_id === hitlId || e.payload?.request_id === hitlId)
        );
        if (matchIndex !== -1) {
          result[matchIndex] = { ...result[matchIndex], ...evt };
          continue;
        }
      }
    }

    // 5. Check agent_finished duplication by run_id
    if (evt.event_type === 'agent_finished' && evt.run_id) {
      const matchIndex = result.findIndex(
        (e) => e.event_type === 'agent_finished' && e.run_id === evt.run_id
      );
      if (matchIndex !== -1) {
        result[matchIndex] = { ...result[matchIndex], ...evt };
        continue;
      }
    }

    result.push(evt);
  }

  return result;
}

export const useAppStore = create<AppState>((set) => ({
  conversations: [],
  activeConversationId: null,
  isLoadingConversations: false,
  apiError: null,

  events: [],
  isLoadingEvents: false,
  isStreaming: false,
  selectedEventId: null,

  activeOverlayPanel: null,

  fetchConversations: async () => {
    set({ isLoadingConversations: true, apiError: null });
    try {
      const conversations = await api.getConversations();
      set((state) => ({
        conversations,
        isLoadingConversations: false,
        apiError: null,
        activeConversationId: state.activeConversationId || (conversations[0]?.id || null)
      }));
    } catch (error) {
      console.error('Error fetching conversations:', error);
      set({ 
        isLoadingConversations: false, 
        apiError: error instanceof Error ? error.message : 'Failed to connect to backend server'
      });
    }
  },

  createConversation: async (title: string) => {
    const newConv = await api.createConversation(title);
    set((state) => ({
      conversations: [newConv, ...state.conversations],
      activeConversationId: newConv.id,
      events: [],
      selectedEventId: null,
    }));
    return newConv;
  },

  deleteConversation: async (id: string) => {
    await api.deleteConversation(id);
    set((state) => {
      const nextConversations = state.conversations.filter((c) => c.id !== id);
      const wasActive = state.activeConversationId === id;
      return {
        conversations: nextConversations,
        activeConversationId: wasActive ? (nextConversations[0]?.id || null) : state.activeConversationId,
        events: wasActive ? [] : state.events,
        selectedEventId: wasActive ? null : state.selectedEventId,
      };
    });
  },

  setActiveConversationId: (id: string | null) => {
    set({
      activeConversationId: id,
      events: [],
      selectedEventId: null,
      isStreaming: false,
    });
  },

  loadStaticEvents: async (id: string) => {
    set({ isLoadingEvents: true });
    try {
      const fetched = await api.getConversationEvents(id);
      set((state) => ({
        events: deduplicateEvents([...state.events, ...fetched]),
        isLoadingEvents: false,
      }));
    } catch (error) {
      console.error('Error loading static events:', error);
      set({ isLoadingEvents: false });
    }
  },

  addEvent: (event: TelemetryEvent) => {
    set((state) => ({
      events: deduplicateEvents([...state.events, event]),
    }));
  },

  setStreaming: (isStreaming: boolean) => {
    set({ isStreaming });
  },

  setSelectedEventId: (eventId: string | null) => {
    set({ selectedEventId: eventId });
  },

  setActiveOverlayPanel: (panel: OverlayPanel) => {
    set({ activeOverlayPanel: panel });
  },

  submitHitlResponse: async (hitlId: string, response: any) => {
    try {
      await api.submitHitlResponse(hitlId, response);

      // Find and update the hitl_request event in the local store state to signify completion
      set((state) => {
        const nextEvents = state.events.map((e) => {
          if (
            e.event_type === 'hitl_request' &&
            (e.payload?.hitl_id === hitlId || e.payload?.request_id === hitlId)
          ) {
            return { ...e, status: 'completed' as const };
          }
          return e;
        });

        // Add the hitl_response event to the local store trace
        const hitlResponseEvent: TelemetryEvent = {
          event_id: `evt_hitl_res_${Math.random().toString(36).substring(2, 9)}`,
          session_id: state.events[0]?.session_id || 'ses_unknown',
          conversation_id: state.activeConversationId || '',
          run_id: state.events[0]?.run_id || 'run_unknown',
          timestamp: new Date().toISOString(),
          event_type: 'hitl_response',
          status: 'running',
          payload: {
            hitl_id: hitlId,
            request_id: hitlId,
            response,
          },
        };

        return {
          events: deduplicateEvents([...nextEvents, hitlResponseEvent]),
        };
      });

      // Refetch full event history from GET /api/v1/conversations/{id}/events
      const currentActiveId = useAppStore.getState().activeConversationId;
      if (currentActiveId) {
        setTimeout(async () => {
          try {
            const freshEvents = await api.getConversationEvents(currentActiveId);
            if (freshEvents && freshEvents.length > 0) {
              set((state) => ({
                events: deduplicateEvents([...state.events, ...freshEvents]),
              }));
            }
          } catch (err) {
            console.error('Failed to refetch post-HITL events history:', err);
          }
        }, 800);
      }
    } catch (error) {
      console.error('Error submitting HITL response:', error);
      // Update the hitl_request event to failed status in local store
      set((state) => {
        const nextEvents = state.events.map((e) => {
          if (
            e.event_type === 'hitl_request' &&
            (e.payload?.hitl_id === hitlId || e.payload?.request_id === hitlId)
          ) {
            return { ...e, status: 'failed' as const };
          }
          return e;
        });
        return { events: nextEvents };
      });
      throw error;
    }
  },
}));
export default useAppStore;
