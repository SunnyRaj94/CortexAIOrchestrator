import React, { useState } from 'react';
import { TelemetryEvent } from '../services/types';
import { 
  CheckCircle2, 
  Circle, 
  ChevronDown, 
  ChevronRight, 
  Cpu, 
  Wrench, 
  ListOrdered,
  AlertCircle
} from 'lucide-react';

interface ExecutionTimelineProps {
  events: TelemetryEvent[];
}

export const ExecutionTimeline: React.FC<ExecutionTimelineProps> = ({ events }) => {
  const [isExpanded, setIsExpanded] = useState(true);

  if (events.length === 0) return null;

  // Derive execution steps from telemetry stream
  const steps = events.map((evt, idx) => {
    let title: string = evt.event_type;
    let icon = Circle;
    let status: 'completed' | 'running' | 'failed' | 'pending' = 'completed';

    if (evt.event_type === 'user_message' || evt.event_type === 'user_prompt') {
      title = `User Prompt: "${(evt.payload?.content || evt.payload?.text || evt.payload?.prompt || '').slice(0, 30)}"`;
      icon = Circle;
    } else if (evt.event_type === 'agent_response' || evt.event_type === 'agent_message') {
      title = `Agent Output: "${(evt.payload?.content || evt.payload?.text || evt.payload?.response || '').slice(0, 30)}"`;
      icon = Cpu;
    } else if (evt.event_type === 'agent_started') {
      title = `Agent Run Started (${evt.payload?.agent_name || 'Agent'})`;
      icon = Cpu;
    } else if (evt.event_type === 'agent_finished') {
      title = 'Agent Execution Finished';
      icon = CheckCircle2;
    } else if (evt.event_type.startsWith('tool_')) {
      title = `Tool Execution: ${evt.payload?.name || evt.payload?.tool_name || evt.payload?.tool || 'System Action'}`;
      icon = Wrench;
      if (evt.event_type === 'tool_failed') status = 'failed';
    } else if (evt.event_type === 'hitl_request') {
      title = 'Human Intercept Approval';
      icon = AlertCircle;
      status = evt.status === 'waiting_hitl' ? 'running' : 'completed';
    } else if (evt.payload?.content || evt.payload?.response) {
      title = 'Agent Reasoning & Synthesis';
      icon = Cpu;
    } else if (idx === events.length - 1) {
      status = 'running';
    }

    return {
      id: evt.event_id || `step-${idx}`,
      title,
      timestamp: new Date(evt.timestamp).toLocaleTimeString(),
      icon,
      status
    };
  });

  return (
    <div className="mx-6 my-4 bg-[#111318] border border-[#2B2F38] rounded-xl overflow-hidden shadow-xl text-xs font-sans">
      {/* Header Accordion Toggle */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-4 py-2.5 bg-[#171A21] border-b border-[#2B2F38] flex items-center justify-between text-neutral-300 hover:text-white transition-colors"
      >
        <div className="flex items-center gap-2 font-mono font-semibold text-[11px] uppercase tracking-wider text-indigo-400">
          <ListOrdered className="w-3.5 h-3.5" />
          <span>Execution Timeline Graph ({steps.length} steps)</span>
        </div>
        <div className="flex items-center gap-2 text-neutral-500">
          <span className="text-[10px] font-mono">
            {isExpanded ? 'Collapse Graph' : 'Expand Graph'}
          </span>
          {isExpanded ? <ChevronDown className="w-3.5 h-3.5" /> : <ChevronRight className="w-3.5 h-3.5" />}
        </div>
      </button>

      {/* Vertical Step Nodes */}
      {isExpanded && (
        <div className="p-4 space-y-3">
          {steps.map((step, idx) => {
            const Icon = step.icon;
            const isLast = idx === steps.length - 1;

            return (
              <div key={step.id} className="relative flex items-start gap-3 group">
                {/* Vertical Guideline Track */}
                {!isLast && (
                  <span className="absolute left-[11px] top-6 bottom-0 w-0.5 bg-[#2B2F38] group-hover:bg-indigo-500/40 transition-colors" />
                )}

                {/* Node Status Dot */}
                <div className="relative z-10">
                  {step.status === 'completed' ? (
                    <div className="w-5 h-5 rounded-full bg-emerald-500/10 border border-emerald-500/40 flex items-center justify-center text-emerald-400">
                      <CheckCircle2 className="w-3 h-3" />
                    </div>
                  ) : step.status === 'running' ? (
                    <div className="w-5 h-5 rounded-full bg-blue-500/10 border border-blue-500/40 flex items-center justify-center text-blue-400 animate-pulse">
                      <span className="w-2 h-2 rounded-full bg-blue-400" />
                    </div>
                  ) : (
                    <div className="w-5 h-5 rounded-full bg-red-500/10 border border-red-500/40 flex items-center justify-center text-red-400">
                      <AlertCircle className="w-3 h-3" />
                    </div>
                  )}
                </div>

                {/* Node Label */}
                <div className="flex-1 flex items-center justify-between min-w-0 bg-[#171A21]/60 px-3 py-1.5 rounded-lg border border-[#2B2F38]/60">
                  <div className="flex items-center gap-2 truncate">
                    <Icon className="w-3.5 h-3.5 text-neutral-400 flex-shrink-0" />
                    <span className="text-neutral-200 font-medium truncate">{step.title}</span>
                  </div>
                  <span className="text-[10px] text-neutral-500 font-mono flex-shrink-0 ml-2">
                    {step.timestamp}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
