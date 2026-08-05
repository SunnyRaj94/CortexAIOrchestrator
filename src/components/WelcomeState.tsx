import React from 'react';
import { Sparkles, Cpu, UploadCloud, FolderPlus, Compass, ArrowRight } from 'lucide-react';

interface WelcomeStateProps {
  onQuickAction: (actionText: string) => void;
}

export const WelcomeState: React.FC<WelcomeStateProps> = ({ onQuickAction }) => {
  return (
    <div className="flex-1 flex flex-col items-center justify-center p-8 text-center select-none animate-fade-in max-w-3xl mx-auto">
      {/* Brand Badge */}
      <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-purple-600 to-indigo-600 p-3 text-white shadow-xl shadow-indigo-500/20 mb-6 flex items-center justify-center">
        <Sparkles className="w-6 h-6 animate-pulse" />
      </div>

      <h2 className="text-2xl font-bold text-white tracking-tight mb-2">
        Welcome to Agent Studio
      </h2>
      <p className="text-sm text-neutral-400 max-w-md leading-relaxed mb-8">
        Your autonomous multi-agent developer console. Select an action below or prompt your agent to start building.
      </p>

      {/* Quick Action Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 w-full text-left">
        <button
          onClick={() => onQuickAction('Initialize a new Healthcare Diagnostic Agent workflow schema')}
          className="p-4 rounded-xl bg-[#111318] border border-[#2B2F38] hover:border-indigo-500/50 hover:bg-[#171A21] transition-all group card-hover-elevation"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="w-8 h-8 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center">
              <Cpu className="w-4 h-4" />
            </div>
            <ArrowRight className="w-4 h-4 text-neutral-600 group-hover:text-indigo-400 transition-colors" />
          </div>
          <h3 className="text-xs font-semibold text-white group-hover:text-indigo-300 transition-colors mb-1">
            New Agent Workflow
          </h3>
          <p className="text-[11px] text-neutral-500 leading-normal">
            Scaffold a LangGraph multi-agent graph with tool calling.
          </p>
        </button>

        <button
          onClick={() => onQuickAction('Import existing workflow JSON schema configuration')}
          className="p-4 rounded-xl bg-[#111318] border border-[#2B2F38] hover:border-purple-500/50 hover:bg-[#171A21] transition-all group card-hover-elevation"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="w-8 h-8 rounded-lg bg-purple-500/10 border border-purple-500/20 text-purple-400 flex items-center justify-center">
              <FolderPlus className="w-4 h-4" />
            </div>
            <ArrowRight className="w-4 h-4 text-neutral-600 group-hover:text-purple-400 transition-colors" />
          </div>
          <h3 className="text-xs font-semibold text-white group-hover:text-purple-300 transition-colors mb-1">
            Import Workflow
          </h3>
          <p className="text-[11px] text-neutral-500 leading-normal">
            Load an existing pipeline or agent configuration file.
          </p>
        </button>

        <button
          onClick={() => onQuickAction('Analyze uploaded medical research dataset files')}
          className="p-4 rounded-xl bg-[#111318] border border-[#2B2F38] hover:border-blue-500/50 hover:bg-[#171A21] transition-all group card-hover-elevation"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="w-8 h-8 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-400 flex items-center justify-center">
              <UploadCloud className="w-4 h-4" />
            </div>
            <ArrowRight className="w-4 h-4 text-neutral-600 group-hover:text-blue-400 transition-colors" />
          </div>
          <h3 className="text-xs font-semibold text-white group-hover:text-blue-300 transition-colors mb-1">
            Upload Context Files
          </h3>
          <p className="text-[11px] text-neutral-500 leading-normal">
            Attach PDFs, CSVs, or code docs to agent context.
          </p>
        </button>

        <button
          onClick={() => onQuickAction('Run Fashion Visual Search agent pipeline simulation')}
          className="p-4 rounded-xl bg-[#111318] border border-[#2B2F38] hover:border-emerald-500/50 hover:bg-[#171A21] transition-all group card-hover-elevation"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center">
              <Compass className="w-4 h-4" />
            </div>
            <ArrowRight className="w-4 h-4 text-neutral-600 group-hover:text-emerald-400 transition-colors" />
          </div>
          <h3 className="text-xs font-semibold text-white group-hover:text-emerald-300 transition-colors mb-1">
            Browse Examples
          </h3>
          <p className="text-[11px] text-neutral-500 leading-normal">
            Explore pre-built agent templates and mock telemetry.
          </p>
        </button>
      </div>
    </div>
  );
};
