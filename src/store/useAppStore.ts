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
      set({ conversations, isLoadingConversations: false, apiError: null });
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
      const events = await api.getConversationEvents(id);
      set({ events, isLoadingEvents: false });
    } catch (error) {
      console.error('Error loading static events:', error);
      set({ isLoadingEvents: false });
    }
  },

  addEvent: (event: TelemetryEvent) => {
    set((state) => {
      // Avoid duplicate event insertions by event_id
      const existsById = state.events.some((e) => e.event_id === event.event_id);
      if (existsById) {
        return {
          events: state.events.map((e) => (e.event_id === event.event_id ? event : e)),
        };
      }

      // If user_message has identical content to an existing user_message (e.g. optimistic vs backend event)
      if (event.event_type === 'user_message' && event.payload?.content) {
        const existingIndex = state.events.findIndex(
          (e) => e.event_type === 'user_message' && e.payload?.content === event.payload.content
        );
        if (existingIndex !== -1) {
          const updatedEvents = [...state.events];
          updatedEvents[existingIndex] = event;
          return { events: updatedEvents };
        }
      }

      // Deduplicate hitl_request events by hitl_id / request_id
      if (event.event_type === 'hitl_request') {
        const hitlId = event.payload?.hitl_id || event.payload?.request_id;
        if (hitlId) {
          const existingHitlIndex = state.events.findIndex(
            (e) =>
              e.event_type === 'hitl_request' &&
              (e.payload?.hitl_id === hitlId || e.payload?.request_id === hitlId)
          );
          if (existingHitlIndex !== -1) {
            const updatedEvents = [...state.events];
            updatedEvents[existingHitlIndex] = {
              ...state.events[existingHitlIndex],
              ...event,
            };
            return { events: updatedEvents };
          }
        }
      }

      return {
        events: [...state.events, event],
      };
    });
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
          if (e.event_type === 'hitl_request' && e.payload?.hitl_id === hitlId) {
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
            response,
          },
        };

        return {
          events: [...nextEvents, hitlResponseEvent],
        };
      });

      // Fallback 1: Re-fetch full event history from GET /api/v1/conversations/{id}/events
      const currentActiveId = useAppStore.getState().activeConversationId;
      if (currentActiveId) {
        setTimeout(async () => {
          try {
            const freshEvents = await api.getConversationEvents(currentActiveId);
            if (freshEvents && freshEvents.length > 0) {
              set((state) => {
                const eventMap = new Map<string, TelemetryEvent>();
                state.events.forEach((e) => eventMap.set(e.event_id, e));
                freshEvents.forEach((e) => eventMap.set(e.event_id, e));
                return { events: Array.from(eventMap.values()) };
              });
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
          if (e.event_type === 'hitl_request' && e.payload?.hitl_id === hitlId) {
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
