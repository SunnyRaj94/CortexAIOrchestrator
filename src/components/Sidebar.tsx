import React, { useState } from 'react';
import { useAppStore } from '../store/useAppStore';
import { useUserStore } from '../store/userStore';
import { SidebarProfileMenu } from './SidebarProfileMenu';
import { 
  MessageSquare, 
  Trash2, 
  Plus, 
  Radio, 
  Zap, 
  GitBranch, 
  Sparkles,
  AlertCircle,
  Search,
  PanelLeftClose,
  Settings,
  ChevronDown,
  Plug
} from 'lucide-react';

interface SidebarProps {
  isCollapsed?: boolean;
  onToggleCollapse?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isCollapsed, onToggleCollapse }) => {
  const { 
    conversations, 
    activeConversationId, 
    createConversation, 
    deleteConversation, 
    setActiveConversationId,
    isLoadingConversations,
    loadStaticEvents,
    apiError
  } = useAppStore();

  const { currentUser } = useUserStore();

  const [searchQuery, setSearchQuery] = useState('');
  const [newTitle, setNewTitle] = useState('');
  const [isCreating, setIsCreating] = useState(false);
  const [isTriggersOpen, setIsTriggersOpen] = useState(false);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    try {
      const newConv = await createConversation(newTitle.trim());
      setNewTitle('');
      setIsCreating(false);
      loadStaticEvents(newConv.id);
    } catch (err) {
      console.error('Failed to create conversation:', err);
    }
  };

  const handleSelect = (id: string) => {
    setActiveConversationId(id);
    loadStaticEvents(id);
  };

  const isMockMode = !(window as any).ENV?.API_BASE_URL || (window as any).ENV.API_BASE_URL === 'mock';

  // Filter conversations
  const filteredConversations = conversations.filter(conv => 
    conv.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const mockTriggers = [
    { name: 'Git Commit Hook', status: 'Active', icon: GitBranch, color: 'text-emerald-400 bg-emerald-400/10' },
    { name: 'SSE Event Stream', status: 'Listening', icon: Radio, color: 'text-blue-400 bg-blue-400/10' },
    { name: 'Webhook Port 8080', status: 'Active', icon: Zap, color: 'text-amber-400 bg-amber-400/10' },
  ];

  if (isCollapsed) return null;

  return (
    <aside className="w-full flex flex-col h-full bg-[#0b0c10] text-neutral-300 font-sans select-none">
      {/* Brand Header */}
      <div className="p-3 border-b border-[#1f2937] flex items-center justify-between">
        <div className="flex items-center gap-2 min-w-0">
          <button 
            onClick={onToggleCollapse} 
            className="p-1.5 rounded-lg hover:bg-[#171A21] text-neutral-400 hover:text-white transition-colors"
            title="Collapse Sidebar"
          >
            <PanelLeftClose className="w-4 h-4" />
          </button>
          <div className="bg-gradient-to-tr from-purple-600 to-indigo-600 p-1.5 rounded-lg text-white shadow-lg shadow-indigo-500/20 flex-shrink-0">
            <Sparkles className="w-4 h-4 animate-pulse" />
          </div>
          <div className="truncate">
            <h1 className="font-bold text-white tracking-wide text-xs">Agent Studio</h1>
            <p className="text-[9px] text-neutral-500 font-mono">CONSOLE v1.0.0</p>
          </div>
        </div>

        <div className="flex items-center gap-1 flex-shrink-0">
          {isMockMode ? (
            <div className="px-1.5 py-0.5 rounded-full bg-amber-500/10 border border-amber-500/20 text-amber-400 text-[9px] font-mono">
              MOCK
            </div>
          ) : (
            <div className="px-1.5 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-[9px] font-mono">
              LIVE
            </div>
          )}
          <button className="p-1.5 rounded-lg hover:bg-[#171A21] text-neutral-400 hover:text-white transition-colors" title="Quick Settings">
            <Settings className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {apiError && (
        <div className="mx-3 mt-3 p-2.5 bg-red-950/20 border border-red-900/30 rounded-lg flex items-start gap-2 text-xs text-red-400 font-sans">
          <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0 animate-bounce" />
          <div>
            <div className="font-semibold">Backend Offline</div>
            <div className="text-[10px] text-red-500/80 mt-0.5 leading-relaxed">{apiError}</div>
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 overflow-y-auto px-3 py-3 flex flex-col gap-3">
        {/* Search Bar */}
        <div className="relative">
          <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-neutral-500" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search conversations..."
            className="w-full bg-[#111318] border border-[#2B2F38] rounded-lg pl-8 pr-3 py-1.5 text-xs text-neutral-200 placeholder-neutral-500 focus:outline-none focus:border-indigo-500/60 transition-all font-sans"
          />
        </div>

        {/* New Chat Button */}
        <button
          onClick={() => setIsCreating(!isCreating)}
          className="w-full bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg py-2 px-3 text-xs font-semibold flex items-center justify-center gap-2 shadow-lg shadow-indigo-500/20 transition-all active:scale-[0.98]"
        >
          <Plus className="w-4 h-4" />
          <span>New Chat</span>
        </button>

        {isCreating && (
          <form onSubmit={handleCreate} className="px-1">
            <input
              type="text"
              autoFocus
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              placeholder="Conversation title..."
              className="w-full bg-[#171A21] border border-[#2B2F38] rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-indigo-500 transition-all font-sans placeholder-neutral-600"
            />
          </form>
        )}

        {/* Conversations List */}
        <div className="space-y-1">
          <div className="px-2 py-1 text-[10px] font-semibold text-neutral-500 uppercase tracking-wider flex items-center justify-between">
            <span>Recent Conversations</span>
            <span className="text-neutral-600 font-mono text-[9px]">{filteredConversations.length}</span>
          </div>

          {isLoadingConversations ? (
            <div className="p-3 text-center text-xs text-neutral-500 font-mono animate-pulse">
              Loading workspaces...
            </div>
          ) : filteredConversations.length === 0 ? (
            <div className="p-3 text-center text-xs text-neutral-500 border border-dashed border-[#2B2F38] rounded-lg">
              No conversations found.
            </div>
          ) : (
            filteredConversations.map((conv) => {
              const isActive = activeConversationId === conv.id;
              return (
                <div
                  key={conv.id}
                  onClick={() => handleSelect(conv.id)}
                  className={`group flex items-center justify-between px-3 py-2 rounded-lg cursor-pointer transition-all duration-150 ${
                    isActive 
                      ? 'bg-indigo-600/15 border border-indigo-500/30 text-white font-medium shadow-inner' 
                      : 'border border-transparent hover:bg-[#171A21] text-neutral-400 hover:text-neutral-200'
                  }`}
                >
                  <div className="flex items-center gap-2.5 overflow-hidden flex-grow min-w-0 pr-2">
                    <MessageSquare className={`w-3.5 h-3.5 flex-shrink-0 ${isActive ? 'text-indigo-400' : 'text-neutral-500'}`} />
                    <span className="text-xs truncate">{conv.title}</span>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      if (confirm('Delete this conversation?')) {
                        deleteConversation(conv.id);
                      }
                    }}
                    className="text-neutral-500 hover:text-red-400 transition-all duration-150 p-1 rounded hover:bg-neutral-800 flex-shrink-0 opacity-0 group-hover:opacity-100"
                    title="Delete Conversation"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              );
            })
          )}
        </div>

        {/* Integrations & Triggers Rail */}
        <div className="mt-auto pt-2 border-t border-[#1f2937] space-y-1">
          <button
            onClick={() => setIsTriggersOpen(!isTriggersOpen)}
            className="w-full px-2 py-1.5 rounded-lg flex items-center justify-between text-xs text-neutral-400 hover:text-white hover:bg-[#171A21] transition-colors"
          >
            <div className="flex items-center gap-2">
              <Plug className="w-3.5 h-3.5 text-indigo-400" />
              <span className="font-medium text-xs">Integrations & Triggers</span>
            </div>
            <ChevronDown className={`w-3.5 h-3.5 transition-transform ${isTriggersOpen ? 'rotate-180' : ''}`} />
          </button>

          {isTriggersOpen && (
            <div className="space-y-1.5 pl-2 pt-1">
              {mockTriggers.map((trigger) => {
                const Icon = trigger.icon;
                return (
                  <div 
                    key={trigger.name} 
                    className="flex items-center justify-between p-2 rounded-lg bg-[#111318] border border-[#2B2F38] text-xs"
                  >
                    <div className="flex items-center gap-2 overflow-hidden">
                      <Icon className="w-3.5 h-3.5 text-neutral-400 flex-shrink-0" />
                      <span className="text-neutral-300 truncate text-[11px]">{trigger.name}</span>
                    </div>
                    <span className={`px-1.5 py-0.5 rounded text-[9px] font-mono font-semibold ${trigger.color}`}>
                      {trigger.status}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {/* User Profile Bottom Bar */}
      <div className="p-3 border-t border-[#1f2937]">
        <SidebarProfileMenu userName={currentUser?.user_name || 'Sunny'} />
      </div>
    </aside>
  );
};
