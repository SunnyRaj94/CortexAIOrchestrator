import React, { useState, useEffect, useRef } from 'react';
import { 
  Search, 
  Plus, 
  MessageSquare, 
  Settings, 
  Terminal, 
  PanelRight, 
  Sparkles,
  X
} from 'lucide-react';
import { useAppStore } from '../store/useAppStore';

interface CommandPaletteProps {
  isOpen: boolean;
  onClose: () => void;
  onOpenSettings: () => void;
}

export const CommandPalette: React.FC<CommandPaletteProps> = ({
  isOpen,
  onClose,
  onOpenSettings
}) => {
  const [query, setQuery] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  const { 
    conversations, 
    createConversation, 
    setActiveConversationId,
    setActiveOverlayPanel,
    loadStaticEvents
  } = useAppStore();

  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 50);
      setQuery('');
      setSelectedIndex(0);
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const commands = [
    {
      id: 'cmd-new-chat',
      category: 'Actions',
      title: 'New Conversation',
      subtitle: 'Create a new agent workspace session',
      icon: Plus,
      action: async () => {
        const conv = await createConversation('New Agent Workspace');
        loadStaticEvents(conv.id);
        onClose();
      }
    },
    {
      id: 'cmd-open-settings',
      category: 'Navigation',
      title: 'Open Settings',
      subtitle: 'Configure appearance, API keys, and models',
      icon: Settings,
      action: () => {
        onClose();
        onOpenSettings();
      }
    },
    {
      id: 'cmd-toggle-inspector',
      category: 'Panels',
      title: 'Toggle Inspector Panel',
      subtitle: 'Show session statistics and event breakdown',
      icon: PanelRight,
      action: () => {
        setActiveOverlayPanel('inspector');
        onClose();
      }
    },
    {
      id: 'cmd-toggle-tracer',
      category: 'Panels',
      title: 'Toggle Execution Tracer',
      subtitle: 'View raw execution logs and event stream',
      icon: Terminal,
      action: () => {
        setActiveOverlayPanel('trace');
        onClose();
      }
    },
    ...conversations.map(conv => ({
      id: `cmd-conv-${conv.id}`,
      category: 'Conversations',
      title: conv.title,
      subtitle: `Switch to ${conv.title}`,
      icon: MessageSquare,
      action: () => {
        setActiveConversationId(conv.id);
        loadStaticEvents(conv.id);
        onClose();
      }
    }))
  ];

  const filteredCommands = commands.filter(cmd => 
    cmd.title.toLowerCase().includes(query.toLowerCase()) ||
    cmd.category.toLowerCase().includes(query.toLowerCase())
  );

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setSelectedIndex(prev => (prev + 1) % Math.max(filteredCommands.length, 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setSelectedIndex(prev => (prev - 1 + filteredCommands.length) % Math.max(filteredCommands.length, 1));
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (filteredCommands[selectedIndex]) {
        filteredCommands[selectedIndex].action();
      }
    } else if (e.key === 'Escape') {
      onClose();
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-start justify-center pt-20 p-4 animate-fade-in select-none">
      <div 
        className="w-full max-w-xl bg-[#111318] border border-[#2B2F38] rounded-2xl shadow-2xl overflow-hidden flex flex-col font-sans"
        onKeyDown={handleKeyDown}
      >
        {/* Search Bar */}
        <div className="p-4 border-b border-[#2B2F38] flex items-center gap-3">
          <Search className="w-5 h-5 text-neutral-400 flex-shrink-0" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setSelectedIndex(0);
            }}
            placeholder="Type a command or search conversations... (⌘K)"
            className="w-full bg-transparent text-sm text-white placeholder-neutral-500 focus:outline-none"
          />
          <button onClick={onClose} className="p-1 text-neutral-500 hover:text-white">
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Command List */}
        <div className="max-h-96 overflow-y-auto p-2 space-y-1">
          {filteredCommands.length === 0 ? (
            <div className="p-8 text-center text-xs text-neutral-500 font-mono">
              No matching commands found.
            </div>
          ) : (
            filteredCommands.map((cmd, idx) => {
              const Icon = cmd.icon;
              const isSelected = idx === selectedIndex;
              return (
                <div
                  key={cmd.id}
                  onClick={() => cmd.action()}
                  onMouseEnter={() => setSelectedIndex(idx)}
                  className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl cursor-pointer transition-all ${
                    isSelected 
                      ? 'bg-indigo-600/20 border border-indigo-500/40 text-white' 
                      : 'text-neutral-300 hover:bg-[#171A21]'
                  }`}
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className={`p-2 rounded-lg ${isSelected ? 'bg-indigo-600 text-white' : 'bg-[#171A21] text-neutral-400'}`}>
                      <Icon className="w-4 h-4" />
                    </div>
                    <div className="truncate">
                      <div className="text-xs font-semibold text-white truncate">{cmd.title}</div>
                      <div className="text-[10px] text-neutral-500 truncate">{cmd.subtitle}</div>
                    </div>
                  </div>
                  <span className="text-[10px] font-mono uppercase tracking-wider text-neutral-500 px-2 py-0.5 rounded bg-[#171A21] border border-[#2B2F38]">
                    {cmd.category}
                  </span>
                </div>
              );
            })
          )}
        </div>

        {/* Footer */}
        <div className="px-4 py-2 border-t border-[#2B2F38] bg-[#0B0C10] flex items-center justify-between text-[10px] text-neutral-500 font-mono">
          <div className="flex items-center gap-2">
            <span>↑↓ Navigate</span>
            <span>↵ Select</span>
            <span>Esc Cancel</span>
          </div>
          <div className="flex items-center gap-1 text-indigo-400">
            <Sparkles className="w-3 h-3" />
            <span>Agent Studio Palette</span>
          </div>
        </div>
      </div>
    </div>
  );
};
