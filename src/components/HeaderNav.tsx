import React, { useState } from 'react';
import { 
  PanelLeft, 
  Activity, 
  Cpu, 
  Clock, 
  PanelRight, 
  Terminal,
  Edit2,
  Check,
  Command,
  Settings
} from 'lucide-react';
import { useAppStore } from '../store/useAppStore';

interface HeaderNavProps {
  isSidebarCollapsed?: boolean;
  onToggleSidebar?: () => void;
  onOpenCommandPalette?: () => void;
  onOpenSettings?: () => void;
}

export const HeaderNav: React.FC<HeaderNavProps> = ({ 
  isSidebarCollapsed, 
  onToggleSidebar,
  onOpenCommandPalette,
  onOpenSettings
}) => {
  const { 
    conversations, 
    activeConversationId, 
    activeOverlayPanel, 
    setActiveOverlayPanel 
  } = useAppStore();

  const activeConv = conversations.find(c => c.id === activeConversationId);
  const [isEditing, setIsEditing] = useState(false);
  const [title, setTitle] = useState(activeConv?.title || 'Agent Session');

  // Keep local title input in sync when active conversation changes
  React.useEffect(() => {
    if (activeConv?.title) {
      setTitle(activeConv.title);
    }
  }, [activeConv?.title, activeConversationId]);

  const showInspector = activeOverlayPanel === 'inspector';
  const showTrace = activeOverlayPanel === 'trace';

  return (
    <header className="h-12 border-b border-[#1f2937] bg-[#0b0c10] px-4 flex items-center justify-between text-xs text-neutral-300 font-sans select-none flex-shrink-0 z-20">
      {/* Left Area: Sidebar toggle + Active Agent Title */}
      <div className="flex items-center gap-3 min-w-0">
        {isSidebarCollapsed && (
          <button
            onClick={onToggleSidebar}
            className="p-1.5 rounded-lg hover:bg-[#171A21] text-neutral-400 hover:text-white transition-colors"
            title="Expand Sidebar"
          >
            <PanelLeft className="w-4 h-4" />
          </button>
        )}

        <div className="flex items-center gap-2 min-w-0">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          {isEditing ? (
            <div className="flex items-center gap-1">
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="bg-[#171A21] border border-indigo-500 rounded px-2 py-0.5 text-xs text-white focus:outline-none"
                autoFocus
              />
              <button 
                onClick={() => setIsEditing(false)} 
                className="p-1 text-emerald-400 hover:text-white"
              >
                <Check className="w-3.5 h-3.5" />
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-1.5 group cursor-pointer" onClick={() => setIsEditing(true)}>
              <span className="font-semibold text-white truncate max-w-[200px] sm:max-w-[300px]">
                {activeConv ? activeConv.title : 'Healthcare Agent'}
              </span>
              <Edit2 className="w-3 h-3 text-neutral-500 group-hover:text-neutral-300 transition-colors opacity-0 group-hover:opacity-100" />
            </div>
          )}
        </div>

        <span className="text-neutral-600">|</span>

        {/* Agent Metadata Badges */}
        <div className="hidden md:flex items-center gap-2">
          <span className="px-2 py-0.5 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-[10px] font-medium flex items-center gap-1">
            <Activity className="w-3 h-3" />
            Connected • LangGraph
          </span>
          <span className="px-2 py-0.5 rounded-full bg-purple-500/10 border border-purple-500/20 text-purple-300 text-[10px] font-mono flex items-center gap-1">
            <Cpu className="w-3 h-3" />
            GPT-5
          </span>
        </div>
      </div>

      {/* Right Area: Telemetry Counter + Inspector Panel Toggles */}
      <div className="flex items-center gap-2 flex-shrink-0">
        <button
          onClick={onOpenCommandPalette}
          className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-[#111318] border border-[#2B2F38] text-neutral-400 hover:text-white hover:border-neutral-600 text-xs font-mono transition-all"
          title="Open Command Palette (⌘K)"
        >
          <Command className="w-3.5 h-3.5 text-indigo-400" />
          <span>⌘K</span>
        </button>

        <button
          onClick={onOpenSettings}
          className="p-1.5 rounded-lg bg-[#111318] border border-[#2B2F38] text-neutral-400 hover:text-white hover:border-neutral-600 transition-all"
          title="Open Settings"
        >
          <Settings className="w-3.5 h-3.5" />
        </button>

        <div className="hidden lg:flex items-center gap-1.5 text-[11px] text-neutral-400 font-mono bg-[#111318] px-2.5 py-1 rounded-md border border-[#2B2F38]">
          <Clock className="w-3 h-3 text-amber-400" />
          <span>Runtime: 2m 13s</span>
        </div>

        <div className="flex items-center gap-1.5">
          <button
            onClick={() => setActiveOverlayPanel(showInspector ? null : 'inspector')}
            className={`px-2.5 py-1 rounded-lg border text-xs font-medium flex items-center gap-1.5 transition-all ${
              showInspector
                ? 'bg-indigo-600 border-indigo-500 text-white shadow-lg shadow-indigo-500/20'
                : 'bg-[#111318] border-[#2B2F38] text-neutral-400 hover:text-white hover:border-neutral-600'
            }`}
            title="Toggle Session Inspector"
          >
            <PanelRight className="w-3.5 h-3.5" />
            <span>Inspector</span>
          </button>

          <button
            onClick={() => setActiveOverlayPanel(showTrace ? null : 'trace')}
            className={`px-2.5 py-1 rounded-lg border text-xs font-medium flex items-center gap-1.5 transition-all ${
              showTrace
                ? 'bg-purple-600 border-purple-500 text-white shadow-lg shadow-purple-500/20'
                : 'bg-[#111318] border-[#2B2F38] text-neutral-400 hover:text-white hover:border-neutral-600'
            }`}
            title="Toggle Execution Tracer"
          >
            <Terminal className="w-3.5 h-3.5" />
            <span>Tracer</span>
          </button>
        </div>
      </div>
    </header>
  );
};
