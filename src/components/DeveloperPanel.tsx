import React, { useState } from 'react';
import { useAppStore } from '../store/useAppStore';
import { 
  Code, 
  Clock, 
  Copy, 
  Check, 
  Cpu
} from 'lucide-react';

export const DeveloperPanel: React.FC = () => {
  const { events, selectedEventId } = useAppStore();
  const [activeSubTab, setActiveSubTab] = useState<'payload' | 'tokens' | 'latency'>('payload');
  const [copied, setCopied] = useState(false);

  const selectedEvt = events.find(e => e.event_id === selectedEventId) || events[events.length - 1];

  const handleCopy = () => {
    if (selectedEvt) {
      navigator.clipboard.writeText(JSON.stringify(selectedEvt.payload, null, 2));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="flex flex-col h-full bg-[#0B0C10] text-neutral-300 font-sans text-xs select-none">
      {/* Sub Tab Navigation Header */}
      <div className="p-2 border-b border-[#2B2F38] bg-[#111318] flex items-center gap-1">
        <button
          onClick={() => setActiveSubTab('payload')}
          className={`flex-1 py-1.5 px-2 rounded-lg font-medium text-center flex items-center justify-center gap-1.5 transition-colors ${
            activeSubTab === 'payload' ? 'bg-indigo-600 text-white' : 'text-neutral-400 hover:bg-[#171A21]'
          }`}
        >
          <Code className="w-3.5 h-3.5" />
          <span>Payload JSON</span>
        </button>

        <button
          onClick={() => setActiveSubTab('tokens')}
          className={`flex-1 py-1.5 px-2 rounded-lg font-medium text-center flex items-center justify-center gap-1.5 transition-colors ${
            activeSubTab === 'tokens' ? 'bg-indigo-600 text-white' : 'text-neutral-400 hover:bg-[#171A21]'
          }`}
        >
          <Cpu className="w-3.5 h-3.5" />
          <span>Tokens & Cost</span>
        </button>

        <button
          onClick={() => setActiveSubTab('latency')}
          className={`flex-1 py-1.5 px-2 rounded-lg font-medium text-center flex items-center justify-center gap-1.5 transition-colors ${
            activeSubTab === 'latency' ? 'bg-indigo-600 text-white' : 'text-neutral-400 hover:bg-[#171A21]'
          }`}
        >
          <Clock className="w-3.5 h-3.5" />
          <span>Latency Telemetry</span>
        </button>
      </div>

      {/* Content Area */}
      <div className="flex-1 p-4 overflow-y-auto">
        {activeSubTab === 'payload' && (
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] text-neutral-400">
                EVENT ID: {selectedEvt?.event_id || 'N/A'}
              </span>
              <button
                onClick={handleCopy}
                className="flex items-center gap-1 text-[11px] text-indigo-400 hover:text-indigo-300 font-mono bg-[#171A21] px-2 py-1 rounded border border-[#2B2F38]"
              >
                {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                <span>{copied ? 'Copied' : 'Copy JSON'}</span>
              </button>
            </div>

            <pre className="p-3 bg-[#171A21] border border-[#2B2F38] rounded-xl font-mono text-[11px] text-neutral-200 overflow-x-auto whitespace-pre-wrap">
              {JSON.stringify(selectedEvt?.payload || { status: 'no_event_selected' }, null, 2)}
            </pre>
          </div>
        )}

        {activeSubTab === 'tokens' && (
          <div className="space-y-4 font-mono">
            <div className="p-4 rounded-xl bg-[#171A21] border border-[#2B2F38] space-y-2">
              <div className="text-neutral-400 text-[10px]">TOTAL SESSION TOKENS</div>
              <div className="text-2xl font-bold text-white tracking-wide">1,482 Tokens</div>
              <div className="text-[10px] text-emerald-400">Est. Cost: ~$0.0042 USD</div>
            </div>

            <div className="space-y-2">
              <div className="flex justify-between p-2 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                <span>Prompt Tokens</span>
                <span className="text-white">920</span>
              </div>
              <div className="flex justify-between p-2 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                <span>Completion Tokens</span>
                <span className="text-white">562</span>
              </div>
              <div className="flex justify-between p-2 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                <span>Context Cached</span>
                <span className="text-purple-400">100%</span>
              </div>
            </div>
          </div>
        )}

        {activeSubTab === 'latency' && (
          <div className="space-y-4 font-mono">
            <div className="p-4 rounded-xl bg-[#171A21] border border-[#2B2F38] space-y-2">
              <div className="text-neutral-400 text-[10px]">END-TO-END LATENCY</div>
              <div className="text-2xl font-bold text-amber-400">52 ms</div>
            </div>

            <div className="space-y-2 text-[11px]">
              <div className="flex justify-between p-2 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                <span>Network SSE Connect</span>
                <span className="text-emerald-400">12 ms</span>
              </div>
              <div className="flex justify-between p-2 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                <span>Agent Router Dispatch</span>
                <span className="text-blue-400">6 ms</span>
              </div>
              <div className="flex justify-between p-2 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                <span>LLM Model First Token (TTFT)</span>
                <span className="text-amber-400">34 ms</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
