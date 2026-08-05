import React from 'react';
import { useAppStore } from '../store/useAppStore';
import { 
  X, 
  Terminal, 
  Clock, 
  Cpu, 
  Database, 
  Code, 
  Clipboard,
  Info,
  CheckCircle,
  AlertTriangle
} from 'lucide-react';

export const InspectorPanel: React.FC = () => {
  const { 
    events, 
    selectedEventId, 
    setSelectedEventId,
    setActiveOverlayPanel 
  } = useAppStore();

  const selectedEvent = events.find(e => e.event_id === selectedEventId);

  // Close inspector
  const handleClose = () => {
    setSelectedEventId(null);
    setActiveOverlayPanel(null);
  };

  // Helper to format timestamps nicely
  const formatTime = (ts: string) => {
    return new Date(ts).toISOString().replace('T', ' ').substring(0, 19);
  };

  // Helper to copy payload to clipboard
  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    alert('Copied to clipboard!');
  };

  // Render when no event is selected
  if (!selectedEvent) {
    const totalEvents = events.length;
    const toolRuns = events.filter(e => e.event_type.startsWith('tool_')).length;
    const hitlRequests = events.filter(e => e.event_type === 'hitl_request').length;
    const completedHitl = events.filter(e => e.event_type === 'hitl_request' && e.status === 'completed').length;
    const failedTools = events.filter(e => e.event_type === 'tool_failed').length;

    return (
      <aside className="w-full flex flex-col h-full bg-[#0b0c10] text-neutral-300 font-sans select-none">
        <div className="p-4 border-b border-[#1f2937] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Info className="w-4 h-4 text-indigo-400" />
            <h3 className="font-semibold text-white text-xs tracking-wide uppercase font-mono">📊 Session Inspector</h3>
          </div>
          <button 
            onClick={handleClose}
            className="text-neutral-500 hover:text-white transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-5">
          <div className="p-4 rounded-xl bg-indigo-600/5 border border-indigo-500/10 space-y-3">
            <h4 className="text-xs font-semibold text-indigo-400 uppercase tracking-wider font-mono">Overview</h4>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-[#111318] p-3 rounded-lg border border-[#1f2937]">
                <span className="text-[10px] text-neutral-500 block uppercase font-mono">Total Trace Logs</span>
                <span className="text-xl font-bold text-white font-mono">{totalEvents}</span>
              </div>
              <div className="bg-[#111318] p-3 rounded-lg border border-[#1f2937]">
                <span className="text-[10px] text-neutral-500 block uppercase font-mono">Tool Invocations</span>
                <span className="text-xl font-bold text-white font-mono">{toolRuns}</span>
              </div>
            </div>
          </div>

          <div className="space-y-3">
            <h4 className="text-xs font-semibold text-neutral-400 uppercase tracking-wider font-mono px-1">Pipeline Diagnostics</h4>
            <div className="space-y-2">
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-[#111318]/60 border border-[#1f2937] text-xs">
                <span className="text-neutral-400 flex items-center gap-1.5">
                  <Terminal className="w-3.5 h-3.5 text-neutral-500" />
                  Failed Tool Execution
                </span>
                <span className={`font-mono px-1.5 py-0.5 rounded text-[10px] ${failedTools > 0 ? 'bg-red-500/10 text-red-400 font-bold' : 'bg-neutral-800 text-neutral-500'}`}>
                  {failedTools}
                </span>
              </div>

              <div className="flex items-center justify-between p-2.5 rounded-lg bg-[#111318]/60 border border-[#1f2937] text-xs">
                <span className="text-neutral-400 flex items-center gap-1.5">
                  <Cpu className="w-3.5 h-3.5 text-neutral-500" />
                  HITL Requests Sent
                </span>
                <span className="font-mono bg-neutral-800 text-neutral-400 px-1.5 py-0.5 rounded text-[10px]">
                  {hitlRequests}
                </span>
              </div>

              <div className="flex items-center justify-between p-2.5 rounded-lg bg-[#111318]/60 border border-[#1f2937] text-xs">
                <span className="text-neutral-400 flex items-center gap-1.5">
                  <CheckCircle className="w-3.5 h-3.5 text-neutral-500" />
                  HITL Resolved
                </span>
                <span className="font-mono bg-emerald-500/10 text-emerald-400 px-1.5 py-0.5 rounded text-[10px] font-bold">
                  {completedHitl} / {hitlRequests}
                </span>
              </div>
            </div>
          </div>

          <div className="p-3.5 rounded-lg bg-amber-500/5 border border-amber-500/10 text-[11px] text-neutral-400 leading-relaxed">
            <div className="flex items-center gap-1.5 text-amber-400 font-semibold mb-1 font-mono uppercase tracking-wider">
              <AlertTriangle className="w-3.5 h-3.5" />
              Developer Guide
            </div>
            Select any tool event or message log inside the chat view or trace panel to inspect arguments, outputs, timings, and code outputs in real-time.
          </div>
        </div>
      </aside>
    );
  }

  // Raw code output inspection checks (e.g. view_file or tool returns code)
  const isViewFileTool = selectedEvent.event_type === 'tool_completed' && selectedEvent.payload?.tool_name === 'view_file';
  const rawCodeOutput = isViewFileTool ? selectedEvent.payload?.output : null;

  return (
    <aside className="w-96 flex flex-col h-full bg-[#0b0c10] border-l border-[#1f2937] text-neutral-300 font-sans select-none">
      {/* Inspector Header */}
      <div className="p-4 border-b border-[#1f2937] flex items-center justify-between bg-[#0b0c10]/80">
        <div className="flex items-center gap-2 overflow-hidden">
          <Terminal className="w-4 h-4 text-indigo-400 flex-shrink-0" />
          <h3 className="font-semibold text-white text-sm truncate">Inspect Event</h3>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => copyToClipboard(JSON.stringify(selectedEvent, null, 2))}
            className="p-1.5 rounded hover:bg-neutral-800 text-neutral-400 hover:text-white transition-colors"
            title="Copy Raw JSON"
          >
            <Clipboard className="w-4 h-4" />
          </button>
          <button 
            onClick={handleClose}
            className="text-neutral-500 hover:text-white transition-colors p-1"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Main Inspector Body */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Event Meta Details Card */}
        <div className="p-3.5 rounded-lg bg-[#111318] border border-[#1f2937] text-xs space-y-2">
          <div className="flex justify-between items-center pb-2 border-b border-[#1f2937]">
            <span className="text-[10px] text-neutral-500 uppercase font-mono">Event Type</span>
            <span className="font-mono bg-indigo-500/10 text-indigo-400 px-1.5 py-0.5 rounded text-[10px] font-semibold">
              {selectedEvent.event_type}
            </span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-[10px] text-neutral-500 uppercase font-mono">Timestamp</span>
            <span className="font-mono text-neutral-300 text-[10px]">{formatTime(selectedEvent.timestamp)}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-[10px] text-neutral-500 uppercase font-mono">Status</span>
            <span className={`font-mono text-[10px] font-semibold px-1.5 py-0.5 rounded ${
              selectedEvent.status === 'completed' ? 'text-emerald-400 bg-emerald-400/10' :
              selectedEvent.status === 'failed' ? 'text-red-400 bg-red-400/10' :
              selectedEvent.status === 'waiting_hitl' ? 'text-amber-400 bg-amber-400/10' :
              'text-blue-400 bg-blue-400/10'
            }`}>
              {selectedEvent.status}
            </span>
          </div>
          {selectedEvent.payload?.duration_ms !== undefined && (
            <div className="flex justify-between items-center">
              <span className="text-[10px] text-neutral-500 uppercase font-mono">Duration</span>
              <span className="font-mono text-neutral-300 text-[10px] flex items-center gap-1">
                <Clock className="w-3 h-3 text-neutral-500" />
                {selectedEvent.payload.duration_ms} ms
              </span>
            </div>
          )}
          <div className="pt-2 border-t border-[#1f2937] text-[10px] text-neutral-500 space-y-1">
            <div className="truncate"><span className="font-mono text-neutral-600">RUN:</span> {selectedEvent.run_id}</div>
            <div className="truncate"><span className="font-mono text-neutral-600">SESS:</span> {selectedEvent.session_id}</div>
          </div>
        </div>

        {/* View File Code Preview (if active) */}
        {rawCodeOutput && (
          <div className="space-y-1.5">
            <div className="flex items-center gap-1.5 px-1 text-xs font-semibold text-neutral-400 uppercase tracking-wider font-mono">
              <Code className="w-3.5 h-3.5 text-indigo-400" />
              <span>Workspace Code Viewer</span>
            </div>
            <div className="bg-[#050508] border border-[#1f2937] rounded-lg overflow-x-auto p-3 text-[11px] font-mono text-emerald-400 leading-normal max-h-64 overflow-y-auto shadow-inner">
              <pre>{rawCodeOutput}</pre>
            </div>
          </div>
        )}

        {/* Raw payload details */}
        <div className="space-y-1.5 flex-1 flex flex-col min-h-0">
          <div className="flex items-center gap-1.5 px-1 text-xs font-semibold text-neutral-400 uppercase tracking-wider font-mono">
            <Database className="w-3.5 h-3.5 text-indigo-400" />
            <span>Event Payload</span>
          </div>
          <div className="flex-1 bg-[#111318] border border-[#1f2937] rounded-lg p-3 text-[11px] font-mono text-neutral-300 leading-normal overflow-auto max-h-96 shadow-inner">
            <pre className="whitespace-pre-wrap word-break-all">
              {JSON.stringify(selectedEvent.payload, null, 2)}
            </pre>
          </div>
        </div>
      </div>
    </aside>
  );
};
