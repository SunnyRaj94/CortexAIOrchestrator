import React from 'react';
import { Zap, Wrench, CheckCircle2 } from 'lucide-react';

export const StatusBar: React.FC = () => {
  return (
    <footer className="h-6 border-t border-[#1f2937] bg-[#08090c] px-3 flex items-center justify-between text-[10px] text-neutral-400 font-mono select-none flex-shrink-0 z-20">
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-1.5 text-emerald-400">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
          <span>Connected</span>
        </div>

        <span className="text-neutral-700">•</span>
        <span className="text-neutral-400">FastAPI</span>

        <span className="text-neutral-700">•</span>
        <span className="text-neutral-400">LangGraph</span>

        <span className="text-neutral-700">•</span>
        <span className="text-purple-400">GPT-5</span>

        <span className="text-neutral-700">•</span>
        <span className="text-blue-400">SSE</span>
      </div>

      <div className="flex items-center gap-3">
        <div className="flex items-center gap-1 text-neutral-400">
          <Zap className="w-3 h-3 text-amber-400" />
          <span>24ms</span>
        </div>

        <span className="text-neutral-700">•</span>
        <div className="flex items-center gap-1 text-neutral-400">
          <Wrench className="w-3 h-3 text-indigo-400" />
          <span>18 Tools</span>
        </div>

        <span className="text-neutral-700">•</span>
        <div className="flex items-center gap-1 text-emerald-400">
          <CheckCircle2 className="w-3 h-3 text-emerald-400" />
          <span>Ready</span>
        </div>
      </div>
    </footer>
  );
};
