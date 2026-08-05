import React, { useState, useRef, useEffect } from 'react';
import { useAppStore } from '../store/useAppStore';
import { useUserStore } from '../store/userStore';
import { api } from '../services/api';
import { TelemetryEvent } from '../services/types';
import { useVirtualizer } from '@tanstack/react-virtual';
import { 
  Send, 
  Paperclip, 
  Cpu, 
  User, 
  Terminal, 
  Clock, 
  AlertCircle, 
  FileText, 
  X,
  UploadCloud,
  CheckCircle,
  CheckCircle2,
  Play
} from 'lucide-react';

export const ChatView: React.FC = () => {
  const { 
    events, 
    activeConversationId, 
    addEvent, 
    isStreaming, 
    setStreaming, 
    submitHitlResponse,
    setSelectedEventId,
    createConversation,
    loadStaticEvents
  } = useAppStore();

  const currentUser = useUserStore((state) => state.currentUser);

  const [inputMessage, setInputMessage] = useState('');
  const [attachedFiles, setAttachedFiles] = useState<{ name: string; size: string }[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [hitlInputs, setHitlInputs] = useState<Record<string, Record<string, any>>>({});
  const [emptyConvTitle, setEmptyConvTitle] = useState('');
  const [isCreatingEmpty, setIsCreatingEmpty] = useState(false);

  const parentRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Compute mock mode flag here (above all hooks) so it is stable across renders
  const isMockMode = !(window as any).ENV?.API_BASE_URL || (window as any).ENV.API_BASE_URL === 'mock';

  // Virtualizer setup for rendering large numbers of telemetry event logs smoothly
  const rowVirtualizer = useVirtualizer({
    count: events.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 90, // reasonable default estimated item height in px
    overscan: 5,
  });

  // Auto-scroll to bottom of chat when new events arrive
  useEffect(() => {
    if (events.length > 0) {
      rowVirtualizer.scrollToIndex(events.length - 1, { align: 'end', behavior: 'smooth' });
    }
  }, [events, rowVirtualizer]);

  // Load static event history whenever the active conversation changes
  useEffect(() => {
    if (activeConversationId) {
      loadStaticEvents(activeConversationId);
    }
  }, [activeConversationId, loadStaticEvents]);

  // Persistent SSE stream opened once per conversation (real backend mode)
  useEffect(() => {
    if (!activeConversationId || isMockMode) return;
    setStreaming(true);
    const cleanup = api.streamConversationEvents(
      activeConversationId,
      (evt) => { addEvent(evt); },
      () => setStreaming(false)
    );
    return cleanup;
  }, [activeConversationId, isMockMode]);

  const handleCreateEmpty = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!emptyConvTitle.trim()) return;
    try {
      const newConv = await createConversation(emptyConvTitle.trim());
      setEmptyConvTitle('');
      setIsCreatingEmpty(false);
      loadStaticEvents(newConv.id);
    } catch (err) {
      console.error('Failed to create empty workspace conversation:', err);
    }
  };

  if (!activeConversationId) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-[#0f111a] text-neutral-400 font-sans p-8">
        <div className="text-center max-w-md p-8 border border-dashed border-[#1f2937] rounded-2xl bg-[#0b0c10]/40 backdrop-blur-md">
          <div className="bg-indigo-600/10 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4 border border-indigo-500/20 text-indigo-400">
            <Cpu className="w-8 h-8" />
          </div>
          <h2 className="text-lg font-bold text-white mb-2">No Workspace Active</h2>
          <p className="text-sm text-neutral-500 mb-6">
            Select an existing conversation from the sidebar or initialize a new one to begin.
          </p>

          {!isCreatingEmpty ? (
            <button
              onClick={() => setIsCreatingEmpty(true)}
              className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-xs rounded-lg transition-colors shadow-lg shadow-indigo-500/10"
            >
              Initialize New Conversation
            </button>
          ) : (
            <form onSubmit={handleCreateEmpty} className="w-full">
              <input
                type="text"
                autoFocus
                value={emptyConvTitle}
                onChange={(e) => setEmptyConvTitle(e.target.value)}
                placeholder="Enter workspace name and press Enter..."
                className="w-full bg-[#111318] border border-[#374151] rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-indigo-500 transition-all font-sans"
              />
              <div className="flex justify-end gap-2 mt-2">
                <button
                  type="button"
                  onClick={() => setIsCreatingEmpty(false)}
                  className="px-3 py-1.5 text-[11px] text-neutral-400 hover:text-neutral-200 transition-colors"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    );
  }



  // In mock mode we still provide a manual trigger to simulate a run
  const triggerSimulationRun = (promptText?: string) => {
    setStreaming(true);
    api.streamConversationEvents(
      activeConversationId,
      (evt) => {
        addEvent(evt);
      },
      () => setStreaming(false),
      promptText
    );
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMessage.trim() && attachedFiles.length === 0) return;

    const messageText = inputMessage + (attachedFiles.length > 0 ? `\n\n[Attached: ${attachedFiles.map(f => f.name).join(', ')}]` : '');

    // Clear UI fields immediately
    setInputMessage('');
    setAttachedFiles([]);

    // Always add local user message event so it appears instantly in the UI
    const userEvent: TelemetryEvent = {
      event_id: `evt_user_${Math.random().toString(36).substring(2, 9)}`,
      session_id: 'ses_interactive',
      conversation_id: activeConversationId,
      run_id: `run_${Math.random().toString(36).substring(2, 9)}`,
      timestamp: new Date().toISOString(),
      event_type: 'user_message',
      status: 'completed',
      payload: { role: 'user', content: messageText },
    };
    addEvent(userEvent);

    if (isMockMode) {
      setTimeout(() => {
        triggerSimulationRun(messageText);
      }, 400);
      return;
    }

    // Real backend POST – let the persistent SSE stream deliver the response
    try {
      await api.sendMessage(
        activeConversationId,
        messageText,
        'ResearchAgent',
        currentUser
          ? {
              user_id: currentUser.user_id,
              user_name: currentUser.user_name,
              email: currentUser.email,
              role: currentUser.role,
            }
          : undefined
      );
    } catch (err) {
      console.error('Failed to send message:', err);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const filesList = Array.from(e.dataTransfer.files).map(file => ({
        name: file.name,
        size: `${(file.size / 1024).toFixed(1)} KB`
      }));
      setAttachedFiles(prev => [...prev, ...filesList]);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const filesList = Array.from(e.target.files).map(file => ({
        name: file.name,
        size: `${(file.size / 1024).toFixed(1)} KB`
      }));
      setAttachedFiles(prev => [...prev, ...filesList]);
    }
  };

  const removeAttachedFile = (idx: number) => {
    setAttachedFiles(prev => prev.filter((_, i) => i !== idx));
  };

  const handleHitlChange = (hitlId: string, field: string, value: any) => {
    setHitlInputs(prev => ({
      ...prev,
      [hitlId]: {
        ...(prev[hitlId] || {}),
        [field]: value
      }
    }));
  };

  const handleHitlSubmit = async (hitlId: string, schema: any) => {
    const values = hitlInputs[hitlId] || {};
    const finalResponse: Record<string, any> = {};
    if (schema?.properties) {
      Object.keys(schema.properties).forEach(key => {
        finalResponse[key] = values[key] !== undefined ? values[key] : (schema.properties[key].default ?? '');
      });
    } else {
      finalResponse['response'] = values['response'] || 'Approved';
    }

    try {
      await submitHitlResponse(hitlId, finalResponse);
      setTimeout(() => {
        triggerSimulationRun();
      }, 500);
    } catch (err) {
      console.error('Failed to submit HITL response', err);
    }
  };

  return (
    <div 
      className="flex-grow flex flex-col h-full max-h-screen overflow-hidden bg-[#0f111a] relative"
      onDragOver={handleDragOver}
    >
      {/* Top Banner */}
      <div className="h-14 border-b border-[#1f2937] flex items-center justify-between px-6 bg-[#0b0c10]/80 backdrop-blur z-10">
        <div>
          <h2 className="text-sm font-semibold text-white">Execution Sandbox</h2>
          <p className="text-[10px] text-neutral-500 font-mono">ACTIVE CONVERSATION: {activeConversationId}</p>
        </div>
        <div className="flex items-center gap-3">
          {isMockMode && events.length > 0 && !isStreaming && (
            <button
              onClick={() => triggerSimulationRun()}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition-colors shadow-lg shadow-indigo-500/10"
            >
              <Play className="w-3.5 h-3.5 fill-current" />
              Simulate Run
            </button>
          )}
          {isStreaming && (
            <div className="flex items-center gap-2 text-indigo-400 text-xs font-mono">
              <span className="w-2 h-2 rounded-full bg-indigo-500 animate-ping" />
              Agent Streaming...
            </div>
          )}
        </div>
      </div>

      {/* Drag and Drop Full Screen Overlay */}
      {isDragging && (
        <div 
          className="absolute inset-0 bg-[#0f111a]/90 border-4 border-dashed border-indigo-500/50 m-4 rounded-2xl flex flex-col items-center justify-center z-50 backdrop-blur-sm transition-all duration-300"
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <UploadCloud className="w-16 h-16 text-indigo-400 mb-4 animate-bounce" />
          <h3 className="text-xl font-bold text-white">Ingest Files into Agent Context</h3>
          <p className="text-sm text-neutral-400 mt-1">Drop documents, schemas, or source files here.</p>
        </div>
      )}

      {/* Scrollable Container with useVirtualizer */}
      <div 
        ref={parentRef}
        className="flex-1 overflow-y-auto p-6 scroll-smooth"
      >
        {events.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center text-neutral-500 py-20">
            <Cpu className="w-12 h-12 text-neutral-600 mb-3" />
            <p className="text-sm font-medium">No execution history loaded.</p>
            <p className="text-xs text-neutral-600 mt-1">Type a prompt below or click "Simulate Run" to populate telemetry events.</p>
          </div>
        ) : (
          <div 
            style={{
              height: `${rowVirtualizer.getTotalSize()}px`,
              width: '100%',
              position: 'relative',
            }}
          >
            {rowVirtualizer.getVirtualItems().map((virtualItem) => {
              const evt = events[virtualItem.index];
              if (!evt) return null;
              const isUser = evt.event_type === 'user_message';
              const isAgent = evt.event_type === 'agent_message' || evt.event_type === 'agent_response';
              const isThinking = evt.event_type === 'agent_thinking';
              const isHitl = evt.event_type === 'hitl_request';
              const isHitlResponse = evt.event_type === 'hitl_response';
              const isTool = ['tool_started', 'tool_completed', 'tool_failed'].includes(evt.event_type);
              const isSystem = evt.event_type === 'system_message';
              const isClear = evt.event_type === 'clear_conversation';
              const isFinished = evt.event_type === 'agent_finished';
              const isStarted = evt.event_type === 'agent_started';
              const isKnown = isUser || isAgent || isThinking || isHitl || isHitlResponse || isTool || isSystem || isClear || isFinished || isStarted;

              return (
                <div
                  key={virtualItem.key}
                  ref={rowVirtualizer.measureElement}
                  data-index={virtualItem.index}
                  style={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    width: '100%',
                    transform: `translateY(${virtualItem.start}px)`,
                    paddingBottom: '24px', // acts as the spacing margin-bottom
                  }}
                >
                  {isUser && (
                    <div className="flex gap-4 max-w-3xl mr-auto w-full group">
                      <div className="w-8 h-8 rounded-full bg-neutral-800 border border-neutral-700 flex items-center justify-center text-neutral-300 flex-shrink-0">
                        <User className="w-4 h-4" />
                      </div>
                      <div className="flex-1 space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-semibold text-neutral-300">User</span>
                          <span className="text-[10px] text-neutral-600 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <div className="text-sm text-neutral-300 bg-neutral-800/40 border border-neutral-800/80 rounded-2xl px-4 py-3 leading-relaxed whitespace-pre-wrap">
                          {evt.payload?.content || evt.payload?.text}
                        </div>
                      </div>
                    </div>
                  )}

                  {isAgent && (
                    <div className="flex gap-4 max-w-3xl mr-auto w-full">
                      <div className="w-8 h-8 rounded-full bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400 flex-shrink-0">
                        <Cpu className="w-4 h-4" />
                      </div>
                      <div className="flex-1 space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-semibold text-indigo-400">Agent</span>
                          <span className="text-[10px] text-neutral-600 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <div className="text-sm text-neutral-200 bg-indigo-950/20 border border-indigo-900/40 rounded-2xl px-4 py-3 leading-relaxed whitespace-pre-wrap prose prose-invert max-w-none">
                          {evt.payload?.content || evt.payload?.text || evt.payload?.response}
                        </div>
                      </div>
                    </div>
                  )}

                  {isThinking && (
                    <div className="flex gap-4 max-w-3xl mr-auto w-full">
                      <div className="w-8 h-8 rounded-full bg-[#111318] border border-neutral-800 flex items-center justify-center text-purple-400 flex-shrink-0">
                        <Cpu className="w-4 h-4 animate-pulse" />
                      </div>
                      <div className="flex-1 space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-semibold text-purple-400">Agent Thinking</span>
                          <span className="text-[10px] text-neutral-600 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <div className="text-xs text-neutral-400 bg-neutral-900/30 border border-neutral-800/50 rounded-xl px-4 py-2.5 font-mono italic">
                          {evt.payload?.text || evt.payload?.content}
                        </div>
                      </div>
                    </div>
                  )}

                  {isHitlResponse && (
                    <div className="flex items-center gap-3 my-2">
                      <div className="flex-1 h-px bg-teal-950/60" />
                      <span className="text-[10px] text-teal-400 font-mono font-semibold uppercase tracking-wider px-2.5 py-1 rounded-full bg-teal-500/10 border border-teal-500/20 flex items-center gap-1.5">
                        <CheckCircle2 className="w-3 h-3 text-teal-400" />
                        Human Verification Decision Submitted
                      </span>
                      <div className="flex-1 h-px bg-teal-950/60" />
                    </div>
                  )}

                  {isHitl && (
                    <div className="flex gap-4 max-w-3xl mr-auto w-full">
                      <div className="w-8 h-8 rounded-full bg-amber-950 border border-amber-800 flex items-center justify-center text-amber-400 flex-shrink-0">
                        <AlertCircle className="w-4 h-4" />
                      </div>
                      <div className="flex-1 space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-semibold text-amber-400">Human-In-The-Loop Verification</span>
                          <span className="text-[10px] text-neutral-600 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <div className="bg-amber-950/10 border border-amber-900/35 rounded-2xl p-5 space-y-4">
                          <div>
                            <h4 className="text-xs font-semibold text-amber-400 uppercase tracking-wider mb-1 font-mono">Intercept Prompt</h4>
                            <p className="text-sm text-neutral-200">{evt.payload?.prompt}</p>
                          </div>

                          {evt.status === 'waiting_hitl' ? (
                            <div className="space-y-4 border-t border-amber-900/25 pt-4">
                              {evt.payload.options_schema?.properties ? (
                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                  {Object.entries(evt.payload.options_schema.properties).map(([key, propVal]: [string, any]) => {
                                    const val = hitlInputs[evt.payload.hitl_id]?.[key] !== undefined ? hitlInputs[evt.payload.hitl_id][key] : (propVal.default ?? '');
                                    return (
                                      <div key={key} className="space-y-1.5">
                                        <label className="text-xs font-semibold text-neutral-400 flex items-center gap-1">
                                          {key} {evt.payload.options_schema.required?.includes(key) && <span className="text-red-400 text-[10px]">*</span>}
                                        </label>
                                        {propVal.enum ? (
                                          <select
                                            value={val}
                                            onChange={(e) => handleHitlChange(evt.payload.hitl_id, key, e.target.value)}
                                            className="w-full bg-[#111318] border border-[#374151] rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                                          >
                                            {propVal.enum.map((opt: string) => (
                                              <option key={opt} value={opt}>{opt}</option>
                                            ))}
                                          </select>
                                        ) : propVal.type === 'number' ? (
                                          <input
                                            type="number"
                                            value={val}
                                            onChange={(e) => handleHitlChange(evt.payload.hitl_id, key, Number(e.target.value))}
                                            className="w-full bg-[#111318] border border-[#374151] rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                                          />
                                        ) : (
                                          <input
                                            type="text"
                                            value={val}
                                            onChange={(e) => handleHitlChange(evt.payload.hitl_id, key, e.target.value)}
                                            className="w-full bg-[#111318] border border-[#374151] rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                                          />
                                        )}
                                        {propVal.description && (
                                          <p className="text-[10px] text-neutral-500">{propVal.description}</p>
                                        )}
                                      </div>
                                    );
                                  })}
                                </div>
                              ) : (
                                <div className="space-y-1.5">
                                  <label className="text-xs font-semibold text-neutral-400">Response Message</label>
                                  <textarea
                                    value={hitlInputs[evt.payload.hitl_id]?.response || ''}
                                    onChange={(e) => handleHitlChange(evt.payload.hitl_id, 'response', e.target.value)}
                                    placeholder="Type approval decision..."
                                    rows={2}
                                    className="w-full bg-[#111318] border border-[#374151] rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-amber-500"
                                  />
                                </div>
                              )}

                              <div className="flex justify-end gap-2 pt-2">
                                <button
                                  onClick={() => handleHitlSubmit(evt.payload.hitl_id, evt.payload.options_schema)}
                                  className="px-4 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 text-white font-medium text-xs transition-colors flex items-center gap-1.5 shadow-lg shadow-amber-500/10"
                                >
                                  <CheckCircle className="w-3.5 h-3.5" />
                                  Submit Decision
                                </button>
                              </div>
                            </div>
                          ) : (
                            <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-mono">
                              <CheckCircle className="w-4 h-4 flex-shrink-0" />
                              <span>Verification response successfully submitted to backend agent pipeline.</span>
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  )}

                  {isTool && (
                    <div 
                      onClick={() => setSelectedEventId(evt.event_id)}
                      className="flex gap-4 max-w-3xl mr-auto w-full cursor-pointer hover:bg-neutral-800/10 p-1.5 rounded-lg transition-colors group"
                    >
                      <div className="w-8 h-8 rounded-full bg-neutral-900 border border-neutral-800 flex items-center justify-center text-neutral-500 flex-shrink-0">
                        <Terminal className="w-3.5 h-3.5" />
                      </div>
                      <div className="flex-1 space-y-1">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <span className={`text-xs font-semibold ${evt.event_type === 'tool_failed' ? 'text-red-400' : 'text-neutral-400'}`}>
                              Tool {evt.event_type === 'tool_started' ? 'Started' : evt.event_type === 'tool_failed' ? 'Failed' : 'Completed'}: <span className="font-mono text-neutral-300 font-bold">{evt.payload?.tool_name}</span>
                            </span>
                            <span className="text-[10px] text-neutral-600 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                          </div>
                          <span className="text-[10px] text-indigo-400 font-mono opacity-0 group-hover:opacity-100 transition-opacity">
                            Inspect event &rarr;
                          </span>
                        </div>
                        <div className="text-[11px] text-neutral-500 font-mono bg-neutral-950/20 border border-neutral-900/40 rounded-lg px-3 py-1.5 flex justify-between items-center">
                          <span className="truncate max-w-[80%]">
                            Input: {JSON.stringify(evt.payload?.input)}
                          </span>
                          {evt.payload?.duration_ms && (
                            <span className="flex items-center gap-1 text-[10px] text-neutral-600 font-mono">
                              <Clock className="w-3 h-3" />
                              {evt.payload.duration_ms}ms
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
                  )}

                  {isSystem && (
                    <div className="flex gap-3 max-w-3xl mr-auto w-full">
                      <div className="w-8 h-8 rounded-full bg-indigo-900/30 border border-indigo-500/20 flex items-center justify-center text-indigo-400 flex-shrink-0">
                        <Terminal className="w-3.5 h-3.5" />
                      </div>
                      <div className="flex-1 bg-indigo-950/20 border border-indigo-500/10 rounded-xl px-4 py-3">
                        <div className="flex items-center gap-2 mb-1.5">
                          <span className="text-[10px] font-semibold text-indigo-400 uppercase tracking-wider font-mono">System</span>
                          <span className="text-[10px] text-neutral-600 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <pre className="text-xs text-indigo-200 whitespace-pre-wrap font-mono leading-relaxed">{evt.payload?.content ?? evt.payload?.message ?? JSON.stringify(evt.payload, null, 2)}</pre>
                      </div>
                    </div>
                  )}

                  {isClear && (
                    <div className="flex items-center gap-3 my-2">
                      <div className="flex-1 h-px bg-neutral-800" />
                      <span className="text-[10px] text-neutral-500 font-mono uppercase tracking-wider px-2">Conversation Cleared</span>
                      <div className="flex-1 h-px bg-neutral-800" />
                    </div>
                  )}

                  {isStarted && (
                    <div className="flex items-center gap-3 my-2">
                      <div className="flex-1 h-px bg-indigo-950/60" />
                      <span className="text-[10px] text-indigo-400 font-mono font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-indigo-500/10 border border-indigo-500/20 flex items-center gap-1.5">
                        <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-ping" />
                        Agent Run Started
                      </span>
                      <div className="flex-1 h-px bg-indigo-950/60" />
                    </div>
                  )}

                  {isFinished && (
                    <div className="flex items-center gap-3 my-2">
                      <div className="flex-1 h-px bg-emerald-950/60" />
                      <span className="text-[10px] text-emerald-400 font-mono font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 flex items-center gap-1.5">
                        <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                        Agent Execution Finished
                      </span>
                      <div className="flex-1 h-px bg-emerald-950/60" />
                    </div>
                  )}

                  {!isKnown && (
                    <div className="flex gap-3 max-w-3xl mr-auto w-full opacity-60">
                      <div className="w-8 h-8 rounded-full bg-neutral-900 border border-neutral-800 flex items-center justify-center text-neutral-600 flex-shrink-0">
                        <AlertCircle className="w-3.5 h-3.5" />
                      </div>
                      <div className="flex-1 bg-neutral-900/30 border border-neutral-800/50 rounded-xl px-4 py-3">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-[10px] font-mono text-neutral-500 uppercase tracking-wider">{evt.event_type}</span>
                          <span className="text-[10px] text-neutral-700 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <pre className="text-[11px] text-neutral-400 whitespace-pre-wrap font-mono">{JSON.stringify(evt.payload, null, 2)}</pre>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Input Form Box Area */}
      <div className="p-4 border-t border-[#1f2937] bg-[#0b0c10]/80 backdrop-blur z-10">
        <form onSubmit={handleSendMessage} className="max-w-4xl mx-auto space-y-3">
          {attachedFiles.length > 0 && (
            <div className="flex flex-wrap gap-2 pb-2">
              {attachedFiles.map((file, idx) => (
                <div 
                  key={idx} 
                  className="flex items-center gap-2 bg-indigo-600/10 border border-indigo-500/20 rounded-full pl-3 pr-1.5 py-1 text-xs text-indigo-300"
                >
                  <FileText className="w-3.5 h-3.5" />
                  <span className="font-medium max-w-[150px] truncate">{file.name}</span>
                  <span className="text-[10px] text-indigo-400 font-mono">{file.size}</span>
                  <button 
                    type="button" 
                    onClick={() => removeAttachedFile(idx)}
                    className="p-0.5 rounded-full hover:bg-indigo-500/20 text-indigo-400 hover:text-indigo-200 transition-colors"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              ))}
            </div>
          )}

          <div className="flex items-center gap-2 bg-[#141620] border border-[#2d3142] rounded-xl p-2 focus-within:border-indigo-500 transition-colors shadow-inner">
            <input 
              type="file" 
              ref={fileInputRef}
              onChange={handleFileSelect}
              multiple
              className="hidden" 
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="p-2.5 rounded-lg text-neutral-400 hover:text-neutral-200 hover:bg-neutral-800/50 transition-colors"
              title="Attach configuration/files"
            >
              <Paperclip className="w-4 h-4" />
            </button>
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Send instruction or schema configuration to agent context..."
              className="flex-1 bg-transparent border-0 text-sm text-neutral-200 placeholder-neutral-500 focus:outline-none focus:ring-0 px-2 font-sans"
            />
            <button
              type="submit"
              disabled={!inputMessage.trim() && attachedFiles.length === 0}
              className="p-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white transition-colors disabled:opacity-30 disabled:hover:bg-indigo-600 shadow-md shadow-indigo-500/10 flex items-center justify-center"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
          <div className="flex justify-between items-center text-[10px] text-neutral-500 font-mono px-2">
            <span>Press Enter to send. Drag & drop files anywhere to upload.</span>
            <span>Agent Studio Console</span>
          </div>
        </form>
      </div>
    </div>
  );
};
