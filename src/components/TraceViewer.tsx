import React from 'react';
import { useAppStore } from '../store/useAppStore';
import { TelemetryEvent } from '../services/types';
import { 
  X, 
  Cpu, 
  Terminal, 
  Clock, 
  CheckCircle2, 
  XCircle, 
  AlertCircle,
  HelpCircle,
  Coins,
  ChevronRight
} from 'lucide-react';

export const TraceViewer: React.FC = () => {
  const { 
    events, 
    selectedEventId, 
    setSelectedEventId, 
    setActiveOverlayPanel 
  } = useAppStore();

  const handleClose = () => {
    setActiveOverlayPanel(null);
  };

  const getEventIcon = (type: string, status: string) => {
    switch (type) {
      case 'user_message':
        return <div className="p-1 rounded bg-neutral-800 text-neutral-400"><ChevronRight className="w-3.5 h-3.5" /></div>;
      case 'agent_message':
      case 'agent_response':
        return <div className="p-1 rounded bg-indigo-500/10 text-indigo-400"><Cpu className="w-3.5 h-3.5" /></div>;
      case 'agent_thinking':
        return <div className="p-1 rounded bg-purple-500/10 text-purple-400"><Cpu className="w-3.5 h-3.5 animate-pulse" /></div>;
      case 'hitl_request':
        return <div className={`p-1 rounded ${status === 'completed' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-amber-500/10 text-amber-400'}`}><AlertCircle className="w-3.5 h-3.5" /></div>;
      case 'hitl_response':
        return <div className="p-1 rounded bg-teal-500/10 text-teal-400"><CheckCircle2 className="w-3.5 h-3.5" /></div>;
      case 'tool_started':
        return <div className="p-1 rounded bg-blue-500/10 text-blue-400"><Terminal className="w-3.5 h-3.5" /></div>;
      case 'tool_completed':
        return <div className="p-1 rounded bg-emerald-500/10 text-emerald-400"><CheckCircle2 className="w-3.5 h-3.5" /></div>;
      case 'tool_failed':
        return <div className="p-1 rounded bg-red-500/10 text-red-400"><XCircle className="w-3.5 h-3.5" /></div>;
      default:
        return <div className="p-1 rounded bg-neutral-800 text-neutral-400"><HelpCircle className="w-3.5 h-3.5" /></div>;
    }
  };

  const getEventName = (evt: TelemetryEvent) => {
    switch (evt.event_type) {
      case 'user_message':
        return 'User Prompt';
      case 'agent_message':
      case 'agent_response':
        return 'Agent Response';
      case 'agent_thinking':
        return 'Thinking Process';
      case 'hitl_request':
        return 'HITL Requested';
      case 'hitl_response':
        return 'HITL Approved';
      case 'tool_started':
        return `Start: ${evt.payload?.tool_name || 'unknown'}`;
      case 'tool_completed':
        return `Success: ${evt.payload?.tool_name || 'unknown'}`;
      case 'tool_failed':
        return `Fail: ${evt.payload?.tool_name || 'unknown'}`;
      default:
        return evt.event_type;
    }
  };

  // Mock token cost calculation for premium feel
  const calculateCost = (evt: TelemetryEvent) => {
    if (evt.event_type === 'agent_thinking') {
      const length = (evt.payload?.text || evt.payload?.content || '').length;
      const inputTokens = Math.floor(length / 4) + 120;
      const cost = inputTokens * 0.000015;
      return { tokens: inputTokens, cost: parseFloat(cost.toFixed(6)) };
    }
    if (evt.event_type === 'agent_message' || evt.event_type === 'agent_response') {
      const length = (evt.payload?.content || evt.payload?.text || evt.payload?.response || '').length;
      const outputTokens = Math.floor(length / 4) + 50;
      const cost = outputTokens * 0.000075;
      return { tokens: outputTokens, cost: parseFloat(cost.toFixed(6)) };
    }
    return null;
  };

  return (
    <aside className="w-96 flex flex-col h-full bg-[#0b0c10] border-l border-[#1f2937] text-neutral-300 font-sans select-none">
      {/* Header */}
      <div className="p-4 border-b border-[#1f2937] flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Terminal className="w-4 h-4 text-indigo-400" />
          <h3 className="font-semibold text-white text-sm">Execution Tracer</h3>
        </div>
        <button 
          onClick={handleClose}
          className="text-neutral-500 hover:text-white transition-colors"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* Events list */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {events.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center text-neutral-500 py-20">
            <Clock className="w-10 h-10 text-neutral-600 mb-2" />
            <p className="text-xs">No events to trace yet.</p>
          </div>
        ) : (
          <div className="relative border-l-2 border-[#1f2937] ml-3.5 pl-6 space-y-6">
            {events.map((evt) => {
              const isSelected = selectedEventId === evt.event_id;
              const costData = calculateCost(evt);
              const duration = evt.payload?.duration_ms;

              return (
                <div 
                  key={evt.event_id}
                  onClick={() => setSelectedEventId(evt.event_id)}
                  className={`relative cursor-pointer transition-all p-3 rounded-lg border group ${
                    isSelected 
                      ? 'bg-indigo-600/10 border-indigo-500/30 shadow-lg shadow-indigo-500/5' 
                      : 'bg-[#111318]/40 border-transparent hover:bg-neutral-800/20 hover:border-neutral-800'
                  }`}
                >
                  {/* Timeline Dot Indicator */}
                  <span className="absolute -left-[33px] top-4 bg-[#0b0c10] ring-4 ring-[#0b0c10] rounded-full z-10 transition-transform group-hover:scale-110">
                    {getEventIcon(evt.event_type, evt.status)}
                  </span>

                  {/* Header/Info */}
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs font-semibold text-white truncate max-w-[180px]">
                      {getEventName(evt)}
                    </span>
                    <span className="text-[10px] text-neutral-500 font-mono">
                      {new Date(evt.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                    </span>
                  </div>

                  {/* Body Content Description */}
                  {evt.event_type === 'agent_thinking' && evt.payload?.text && (
                    <p className="text-[11px] text-neutral-400 italic line-clamp-2 mb-2 font-mono">
                      "{evt.payload.text}"
                    </p>
                  )}

                  {evt.event_type.startsWith('tool_') && evt.payload?.input && (
                    <p className="text-[11px] text-neutral-500 font-mono truncate mb-2">
                      input: {JSON.stringify(evt.payload.input)}
                    </p>
                  )}

                  {/* Stats Footer (Duration & Tokens) */}
                  <div className="flex flex-wrap items-center gap-3 mt-1.5 pt-1.5 border-t border-[#1f2937]/50 text-[10px] text-neutral-500 font-mono">
                    {duration !== undefined && (
                      <span className="flex items-center gap-1">
                        <Clock className="w-3 h-3 text-neutral-500" />
                        {duration}ms
                      </span>
                    )}
                    {costData && (
                      <span className="flex items-center gap-1 text-purple-400/80">
                        <Coins className="w-3 h-3 text-purple-400/70" />
                        {costData.tokens} tk (${costData.cost})
                      </span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </aside>
  );
};
