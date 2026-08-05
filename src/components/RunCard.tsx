import React from 'react';
import { MarkdownRenderer } from './MarkdownRenderer';
import { CheckCircle2, Loader2, XCircle, User, Bot } from 'lucide-react';

interface RunCardProps {
  userPrompt: string;
  agentResponse?: string;
  status: 'running' | 'completed' | 'failed';
  timestamp: string;
  agentName?: string;
  className?: string;
}

export const RunCard: React.FC<RunCardProps> = ({
  userPrompt,
  agentResponse,
  status,
  timestamp,
  agentName = 'Agent',
  className = '',
}) => {
  return (
    <div className={`max-w-[760px] mx-auto w-full bg-neutral-900/60 border border-neutral-800/80 rounded-lg p-3.5 space-y-3 shadow-sm ${className}`}>
      {/* User Section */}
      <div className="flex items-start gap-2.5">
        <div className="w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center flex-shrink-0 text-xs mt-0.5">
          <User className="w-3.5 h-3.5" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-baseline justify-between gap-2 mb-1">
            <span className="text-xs font-semibold text-neutral-300">You</span>
            <span className="text-[11px] text-neutral-500 font-mono">{timestamp}</span>
          </div>
          <p className="text-sm text-neutral-200 leading-normal">{userPrompt}</p>
        </div>
      </div>

      {/* Connection Line */}
      <div className="pl-3 py-0.5">
        <div className="h-2 border-l border-neutral-700/50" />
      </div>

      {/* Agent Response & Status Section */}
      <div className="flex items-start gap-2.5">
        <div className="w-6 h-6 rounded-full bg-neutral-800 text-neutral-300 flex items-center justify-center flex-shrink-0 text-xs mt-0.5">
          <Bot className="w-3.5 h-3.5" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2 mb-1.5">
            <span className="text-xs font-semibold text-neutral-200">{agentName}</span>
            <div className="flex items-center gap-1.5 text-[11px] font-medium">
              {status === 'running' && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20">
                  <Loader2 className="w-3 h-3 animate-spin" /> ● Started
                </span>
              )}
              {status === 'completed' && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  <CheckCircle2 className="w-3 h-3" /> ✓ Completed
                </span>
              )}
              {status === 'failed' && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-red-500/10 text-red-400 border border-red-500/20">
                  <XCircle className="w-3 h-3" /> ✕ Failed
                </span>
              )}
            </div>
          </div>
          {agentResponse ? (
            <MarkdownRenderer content={agentResponse} />
          ) : (
            <p className="text-xs text-neutral-500 italic">Thinking...</p>
          )}
        </div>
      </div>
    </div>
  );
};
