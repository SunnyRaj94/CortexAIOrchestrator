import React, { useEffect } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatView } from './components/ChatView';
import { InspectorPanel } from './components/InspectorPanel';
import { TraceViewer } from './components/TraceViewer';
import { LoginScreen } from './components/LoginScreen';
import { useAppStore } from './store/useAppStore';
import { useUserStore } from './store/userStore';

const App: React.FC = () => {
  const { 
    fetchConversations, 
    activeConversationId, 
    loadStaticEvents,
    selectedEventId,
    activeOverlayPanel,
    setActiveOverlayPanel
  } = useAppStore();

  const { currentUser, loadStoredUser } = useUserStore();

  // Load stored user session on mount
  useEffect(() => {
    loadStoredUser();
  }, [loadStoredUser]);

  // Load conversations on mount
  useEffect(() => {
    if (currentUser) {
      fetchConversations();
    }
  }, [fetchConversations, currentUser]);

  // If a conversation becomes active, load its events
  useEffect(() => {
    if (activeConversationId) {
      loadStaticEvents(activeConversationId);
    }
  }, [activeConversationId, loadStaticEvents]);

  // Determine if panels are active
  const isInspectorOpen = activeOverlayPanel === 'inspector' || selectedEventId !== null;
  const isTraceOpen = activeOverlayPanel === 'trace';

  // Toggle active overlay panels exclusively
  const showTrace = isTraceOpen && !selectedEventId;
  const showInspector = isInspectorOpen;
  const isRightPanelOpen = showTrace || showInspector;

  if (!currentUser) {
    return <LoginScreen />;
  }

  return (
    <div className={`grid ${isRightPanelOpen ? 'grid-cols-[280px_1fr_384px]' : 'grid-cols-[280px_1fr]'} h-screen w-screen overflow-hidden bg-[#0b0c10] text-neutral-300 font-sans`}>
      {/* 1. Sidebar - Left Area */}
      <Sidebar />

      {/* 2. Main Chat View - Center Area */}
      <main className="flex-1 flex flex-col min-w-0 h-full relative">
        <ChatView />
      </main>

      {/* 3. Exclusive Right Drawer Panel */}
      {(showTrace || showInspector) && (
        <div className="h-full flex-shrink-0 animate-fade-in border-l border-[#1f2937]">
          {showInspector ? <InspectorPanel /> : <TraceViewer />}
        </div>
      )}

      {/* Quick panel overlay trigger buttons */}
      {activeConversationId && (
        <div className="absolute right-4 bottom-20 flex flex-col gap-2 z-40">
          {!showInspector && (
            <button
              onClick={() => {
                setActiveOverlayPanel('inspector');
              }}
              className="bg-indigo-600 hover:bg-indigo-500 text-white p-3 rounded-full shadow-lg shadow-indigo-500/20 transition-all hover:scale-105"
              title="Open Session Inspector"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="lucide lucide-panel-right"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M15 3v18"/></svg>
            </button>
          )}
          {!showTrace && (
            <button
              onClick={() => {
                setActiveOverlayPanel('trace');
              }}
              className="bg-purple-600 hover:bg-purple-500 text-white p-3 rounded-full shadow-lg shadow-purple-500/20 transition-all hover:scale-105"
              title="Open Execution Tracer"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="lucide lucide-terminal"><polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/></svg>
            </button>
          )}
        </div>
      )}
    </div>
  );
};

export default App;


