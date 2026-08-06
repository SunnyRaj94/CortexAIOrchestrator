import { describe, it, expect, beforeEach, vi } from 'vitest';
import { useAppStore } from '../useAppStore';
import { api } from '../../services/api';
import { TelemetryEvent } from '../../services/types';

const makeEvent = (partial: Partial<TelemetryEvent>): TelemetryEvent => ({
  event_id: `evt_${Math.random().toString(36).substring(2, 9)}`,
  session_id: 'conv_1',
  conversation_id: 'conv_1',
  run_id: 'run_1',
  timestamp: '2026-08-05T08:00:00Z',
  event_type: 'agent_started',
  status: 'running',
  payload: {},
  ...partial,
});

const historyEvents: TelemetryEvent[] = [
  makeEvent({
    event_id: 'evt_history_1',
    event_type: 'user_message',
    status: 'completed',
    payload: { role: 'user', content: 'Analyze patient diagnosis data' },
  }),
  makeEvent({
    event_id: 'evt_history_2',
    event_type: 'agent_response',
    status: 'completed',
    payload: { role: 'agent', content: 'Here is the diagnosis breakdown.' },
  }),
  makeEvent({ event_id: 'evt_history_3', event_type: 'agent_finished', status: 'completed' }),
];

describe('useAppStore.loadStaticEvents', () => {
  beforeEach(() => {
    useAppStore.setState({
      conversations: [],
      activeConversationId: 'conv_1',
      isLoadingConversations: false,
      apiError: null,
      events: [],
      isLoadingEvents: false,
      isStreaming: false,
      selectedEventId: null,
      activeOverlayPanel: null,
    });
    vi.restoreAllMocks();
  });

  it('should merge snapshot with events already delivered over SSE instead of replacing', async () => {
    // SSE already delivered a fresh agent_started (persisted after the GET snapshot was taken)
    const streamedEvent = makeEvent({
      event_id: 'evt_streamed_started',
      event_type: 'agent_started',
      status: 'running',
      timestamp: '2026-08-05T08:00:10Z',
    });
    useAppStore.setState({ events: [streamedEvent] });

    vi.spyOn(api, 'getConversationEvents').mockResolvedValue([...historyEvents]);

    await useAppStore.getState().loadStaticEvents('conv_1');

    const ids = useAppStore.getState().events.map((e) => e.event_id);
    expect(ids).toContain('evt_streamed_started');
    expect(ids).toEqual(['evt_history_1', 'evt_history_2', 'evt_history_3', 'evt_streamed_started']);
  });

  it('should preserve chronological order when snapshot resolves after streamed events', async () => {
    vi.spyOn(api, 'getConversationEvents').mockResolvedValue([...historyEvents]);

    // Simulate loadStaticEvents resolving while streamed events already exist in state
    useAppStore.setState({
      events: [makeEvent({ event_id: 'evt_streamed_think', event_type: 'agent_thinking' })],
    });

    await useAppStore.getState().loadStaticEvents('conv_1');

    const ids = useAppStore.getState().events.map((e) => e.event_id);
    expect(ids).toEqual(['evt_history_1', 'evt_history_2', 'evt_history_3', 'evt_streamed_think']);
  });

  it('should ignore a stale response when the active conversation changed mid-fetch', async () => {
    vi.spyOn(api, 'getConversationEvents').mockResolvedValue([...historyEvents]);

    useAppStore.setState({
      events: [makeEvent({ event_id: 'evt_conv2', conversation_id: 'conv_2' })],
    });
    // User switched to conv_2 while the conv_1 fetch was in flight
    useAppStore.setState({ activeConversationId: 'conv_2' });

    await useAppStore.getState().loadStaticEvents('conv_1');

    const ids = useAppStore.getState().events.map((e) => e.event_id);
    expect(ids).toEqual(['evt_conv2']);
  });
});
