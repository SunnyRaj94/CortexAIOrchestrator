import React, { useEffect, useState, useCallback } from 'react';
import { Sidebar } from './components/Sidebar';
import { ChatView } from './components/ChatView';
import { InspectorPanel } from './components/InspectorPanel';
import { TraceViewer } from './components/TraceViewer';
import { LoginScreen } from './components/LoginScreen';
import { CommandPalette } from './components/CommandPalette';
import { SettingsModal } from './components/SettingsModal';
import { useAppStore } from './store/useAppStore';
import { useUserStore } from './store/userStore';

const App: React.FC = () => {
  const { 
    fetchConversations, 
    activeConversationId, 
    loadStaticEvents,
    selectedEventId,
    activeOverlayPanel
  } = useAppStore();

  const { currentUser, loadStoredUser } = useUserStore();

  // Layout width and collapse state
  const [sidebarWidth, setSidebarWidth] = useState(280);
  const [inspectorWidth, setInspectorWidth] = useState(380);
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [isDraggingLeft, setIsDraggingLeft] = useState(false);
  const [isDraggingRight, setIsDraggingRight] = useState(false);

  // Modals state
  const [isCommandPaletteOpen, setIsCommandPaletteOpen] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  // Keyboard shortcut for ⌘K / Ctrl+K
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setIsCommandPaletteOpen(prev => !prev);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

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

  const showTrace = isTraceOpen && !selectedEventId;
  const showInspector = isInspectorOpen;
  const isRightPanelOpen = showTrace || showInspector;

  // Drag handles for left panel
  const handleLeftMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    setIsDraggingLeft(true);
  };

  // Drag handles for right panel
  const handleRightMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    setIsDraggingRight(true);
  };

  const handleMouseMove = useCallback((e: MouseEvent) => {
    if (isDraggingLeft) {
      const newWidth = Math.min(Math.max(e.clientX, 220), 420);
      setSidebarWidth(newWidth);
    } else if (isDraggingRight) {
      const newWidth = Math.min(Math.max(window.innerWidth - e.clientX, 300), 600);
      setInspectorWidth(newWidth);
    }
  }, [isDraggingLeft, isDraggingRight]);

  const handleMouseUp = useCallback(() => {
    setIsDraggingLeft(false);
    setIsDraggingRight(false);
  }, []);

  useEffect(() => {
    if (isDraggingLeft || isDraggingRight) {
      window.addEventListener('mousemove', handleMouseMove);
      window.addEventListener('mouseup', handleMouseUp);
      document.body.style.userSelect = 'none';
      document.body.style.cursor = 'col-resize';
    } else {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
      document.body.style.userSelect = '';
      document.body.style.cursor = '';
    }
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseup', handleMouseUp);
    };
  }, [isDraggingLeft, isDraggingRight, handleMouseMove, handleMouseUp]);

  if (!currentUser) {
    return <LoginScreen />;
  }

  const effectiveSidebarWidth = isSidebarCollapsed ? 0 : sidebarWidth;

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0b0c10] text-neutral-300 font-sans relative">
      {/* 1. Sidebar - Left Area */}
      <div 
        style={{ width: `${effectiveSidebarWidth}px` }} 
        className={`h-full flex-shrink-0 transition-all duration-150 relative overflow-hidden ${isSidebarCollapsed ? 'w-0 border-none' : 'border-r border-[#1f2937]'}`}
      >
        <Sidebar 
          isCollapsed={isSidebarCollapsed}
          onToggleCollapse={() => setIsSidebarCollapsed(!isSidebarCollapsed)} 
        />
      </div>

      {/* Left Resizer Drag Handle */}
      {!isSidebarCollapsed && (
        <div 
          onMouseDown={handleLeftMouseDown}
          onDoubleClick={() => setSidebarWidth(280)}
          className="w-1.5 hover:w-2 -ml-1 z-30 cursor-col-resize hover:bg-indigo-500/50 active:bg-indigo-500 transition-all h-full"
          title="Drag to resize sidebar • Double-click to reset"
        />
      )}

      {/* 2. Main Workspace View - Center Area */}
      <main className="flex-1 flex flex-col min-w-[400px] h-full relative overflow-hidden">
        <ChatView 
          isSidebarCollapsed={isSidebarCollapsed}
          onToggleSidebar={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
          onOpenCommandPalette={() => setIsCommandPaletteOpen(true)}
          onOpenSettings={() => setIsSettingsOpen(true)}
        />
      </main>

      {/* Right Resizer Drag Handle */}
      {isRightPanelOpen && (
        <div 
          onMouseDown={handleRightMouseDown}
          onDoubleClick={() => setInspectorWidth(380)}
          className="w-1.5 hover:w-2 -mr-1 z-30 cursor-col-resize hover:bg-indigo-500/50 active:bg-indigo-500 transition-all h-full"
          title="Drag to resize inspector • Double-click to reset"
        />
      )}

      {/* 3. Exclusive Right Drawer Panel */}
      {isRightPanelOpen && (
        <div 
          style={{ width: `${inspectorWidth}px` }}
          className="h-full flex-shrink-0 animate-fade-in border-l border-[#1f2937] relative overflow-hidden"
        >
          {showInspector ? <InspectorPanel /> : <TraceViewer />}
        </div>
      )}

      {/* Modals & Overlays */}
      <CommandPalette 
        isOpen={isCommandPaletteOpen}
        onClose={() => setIsCommandPaletteOpen(false)}
        onOpenSettings={() => setIsSettingsOpen(true)}
      />

      <SettingsModal 
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
      />
    </div>
  );
};

export default App;


