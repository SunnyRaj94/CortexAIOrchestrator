import React, { useEffect } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatView } from './components/ChatView';
import { InspectorPanel } from './components/InspectorPanel';
import { useAppStore } from './store/useAppStore';

const App: React.FC = () => {
  const { 
    fetchConversations, 
    activeConversationId, 
    loadStaticEvents,
    selectedEventId,
    activeOverlayPanel,
    setActiveOverlayPanel
  } = useAppStore();

  // Load conversations on mount
  useEffect(() => {
    fetchConversations();
  }, [fetchConversations]);

  // If a conversation becomes active, load its events
  useEffect(() => {
    if (activeConversationId) {
      loadStaticEvents(activeConversationId);
    }
  }, [activeConversationId, loadStaticEvents]);

  // Determine if inspector should be visible
  const isInspectorOpen = activeOverlayPanel === 'inspector' || selectedEventId !== null;

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0b0c10] text-neutral-300 font-sans">
      {/* 1. Sidebar - Left Area */}
      <Sidebar />

      {/* 2. Main Chat View - Center Area */}
      <main className="flex-1 flex flex-col min-w-0 h-full relative">
        <ChatView />
      </main>

      {/* 3. Sidebar toggle and Inspector Panel - Right Area */}
      {isInspectorOpen && (
        <div className="h-full flex-shrink-0 animate-fade-in border-l border-[#1f2937]">
          <InspectorPanel />
        </div>
      )}

      {/* Quick panel overlay trigger buttons */}
      {!isInspectorOpen && activeConversationId && (
        <button
          onClick={() => setActiveOverlayPanel('inspector')}
          className="absolute right-4 bottom-20 bg-indigo-600 hover:bg-indigo-500 text-white p-3 rounded-full shadow-lg shadow-indigo-500/20 transition-all hover:scale-105 z-40"
          title="Open Session Inspector"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="lucide lucide-panel-right"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M15 3v18"/></svg>
        </button>
      )}
    </div>
  );
};

export default App;
