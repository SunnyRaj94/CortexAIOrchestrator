import React, { useState } from 'react';
import { 
  X, 
  Palette, 
  Server, 
  Cpu, 
  Wrench, 
  Terminal, 
  Keyboard, 
  Check
} from 'lucide-react';

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const SettingsModal: React.FC<SettingsModalProps> = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState<'appearance' | 'backend' | 'models' | 'tools' | 'developer' | 'shortcuts'>('appearance');
  const [selectedTheme, setSelectedTheme] = useState('Midnight');
  const [selectedModel, setSelectedModel] = useState('GPT-5');
  const [apiUrl, setApiUrl] = useState('http://localhost:8000');

  if (!isOpen) return null;

  const themes = ['Midnight (Default)', 'Dark High Contrast', 'Cursor Dark', 'Dracula', 'Nord', 'Catppuccin'];
  const models = ['GPT-5', 'Claude 3.5 Sonnet', 'Llama-3-70B-Instruct', 'DeepSeek-V3'];

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 animate-fade-in select-none">
      <div className="w-full max-w-3xl bg-[#111318] border border-[#2B2F38] rounded-2xl shadow-2xl overflow-hidden flex h-[520px] font-sans">
        {/* Left Sidebar Nav Tabs */}
        <div className="w-48 bg-[#0B0C10] border-r border-[#2B2F38] p-3 flex flex-col justify-between">
          <div className="space-y-1">
            <div className="px-3 py-2 text-[10px] font-mono font-bold text-neutral-500 uppercase tracking-wider">
              Settings
            </div>

            <button
              onClick={() => setActiveTab('appearance')}
              className={`w-full px-3 py-2 rounded-xl flex items-center gap-2.5 text-xs font-medium transition-colors text-left ${
                activeTab === 'appearance' ? 'bg-indigo-600/20 text-white border border-indigo-500/30' : 'text-neutral-400 hover:text-white hover:bg-[#171A21]'
              }`}
            >
              <Palette className="w-3.5 h-3.5 text-indigo-400" />
              <span>Appearance</span>
            </button>

            <button
              onClick={() => setActiveTab('backend')}
              className={`w-full px-3 py-2 rounded-xl flex items-center gap-2.5 text-xs font-medium transition-colors text-left ${
                activeTab === 'backend' ? 'bg-indigo-600/20 text-white border border-indigo-500/30' : 'text-neutral-400 hover:text-white hover:bg-[#171A21]'
              }`}
            >
              <Server className="w-3.5 h-3.5 text-blue-400" />
              <span>Backend API</span>
            </button>

            <button
              onClick={() => setActiveTab('models')}
              className={`w-full px-3 py-2 rounded-xl flex items-center gap-2.5 text-xs font-medium transition-colors text-left ${
                activeTab === 'models' ? 'bg-indigo-600/20 text-white border border-indigo-500/30' : 'text-neutral-400 hover:text-white hover:bg-[#171A21]'
              }`}
            >
              <Cpu className="w-3.5 h-3.5 text-purple-400" />
              <span>AI Models</span>
            </button>

            <button
              onClick={() => setActiveTab('tools')}
              className={`w-full px-3 py-2 rounded-xl flex items-center gap-2.5 text-xs font-medium transition-colors text-left ${
                activeTab === 'tools' ? 'bg-indigo-600/20 text-white border border-indigo-500/30' : 'text-neutral-400 hover:text-white hover:bg-[#171A21]'
              }`}
            >
              <Wrench className="w-3.5 h-3.5 text-amber-400" />
              <span>Tools & MCP</span>
            </button>

            <button
              onClick={() => setActiveTab('developer')}
              className={`w-full px-3 py-2 rounded-xl flex items-center gap-2.5 text-xs font-medium transition-colors text-left ${
                activeTab === 'developer' ? 'bg-indigo-600/20 text-white border border-indigo-500/30' : 'text-neutral-400 hover:text-white hover:bg-[#171A21]'
              }`}
            >
              <Terminal className="w-3.5 h-3.5 text-emerald-400" />
              <span>Developer</span>
            </button>

            <button
              onClick={() => setActiveTab('shortcuts')}
              className={`w-full px-3 py-2 rounded-xl flex items-center gap-2.5 text-xs font-medium transition-colors text-left ${
                activeTab === 'shortcuts' ? 'bg-indigo-600/20 text-white border border-indigo-500/30' : 'text-neutral-400 hover:text-white hover:bg-[#171A21]'
              }`}
            >
              <Keyboard className="w-3.5 h-3.5 text-neutral-400" />
              <span>Shortcuts</span>
            </button>
          </div>

          <div className="text-[10px] font-mono text-neutral-600 px-3">
            v1.0.0 Console
          </div>
        </div>

        {/* Tab Body */}
        <div className="flex-1 flex flex-col min-w-0">
          <div className="p-4 border-b border-[#2B2F38] flex items-center justify-between">
            <h3 className="font-bold text-white text-sm capitalize">{activeTab} Settings</h3>
            <button onClick={onClose} className="p-1 text-neutral-500 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="p-6 overflow-y-auto flex-1 space-y-6 text-xs text-neutral-300">
            {activeTab === 'appearance' && (
              <div className="space-y-4">
                <div>
                  <label className="font-semibold text-white block mb-1">Color Theme Preset</label>
                  <p className="text-[#9CA3AF] text-[11px] mb-3">Choose a visual aesthetic theme for your console workspace.</p>
                  <div className="grid grid-cols-2 gap-3">
                    {themes.map(t => (
                      <button
                        key={t}
                        onClick={() => setSelectedTheme(t)}
                        className={`p-3 rounded-xl border text-left flex items-center justify-between transition-all ${
                          selectedTheme === t 
                            ? 'bg-indigo-600/15 border-indigo-500 text-white font-medium' 
                            : 'bg-[#171A21] border-[#2B2F38] text-neutral-400 hover:text-white'
                        }`}
                      >
                        <span>{t}</span>
                        {selectedTheme === t && <Check className="w-4 h-4 text-indigo-400" />}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'backend' && (
              <div className="space-y-4">
                <div>
                  <label className="font-semibold text-white block mb-1">FastAPI Backend Endpoint URL</label>
                  <input
                    type="text"
                    value={apiUrl}
                    onChange={(e) => setApiUrl(e.target.value)}
                    className="w-full bg-[#171A21] border border-[#2B2F38] rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div className="p-4 rounded-xl bg-[#171A21] border border-[#2B2F38] flex items-center justify-between">
                  <div>
                    <div className="font-semibold text-white">Live SSE Stream Mode</div>
                    <div className="text-[11px] text-neutral-500">Receive real-time agent execution events over Server-Sent Events.</div>
                  </div>
                  <span className="px-2 py-1 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-mono text-[10px]">ENABLED</span>
                </div>
              </div>
            )}

            {activeTab === 'models' && (
              <div className="space-y-4">
                <label className="font-semibold text-white block mb-1">Default Model Provider</label>
                <div className="space-y-2">
                  {models.map(m => (
                    <div
                      key={m}
                      onClick={() => setSelectedModel(m)}
                      className={`p-3 rounded-xl border cursor-pointer flex items-center justify-between transition-all ${
                        selectedModel === m 
                          ? 'bg-purple-600/15 border-purple-500 text-white' 
                          : 'bg-[#171A21] border-[#2B2F38] text-neutral-400'
                      }`}
                    >
                      <div className="flex items-center gap-2">
                        <Cpu className="w-4 h-4 text-purple-400" />
                        <span className="font-medium text-white">{m}</span>
                      </div>
                      {selectedModel === m && <Check className="w-4 h-4 text-purple-400" />}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === 'shortcuts' && (
              <div className="space-y-3 font-mono">
                <div className="flex items-center justify-between p-2.5 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                  <span>Global Command Palette</span>
                  <span className="px-2 py-0.5 rounded bg-[#0B0C10] border border-[#2B2F38] text-white">⌘K / Ctrl+K</span>
                </div>
                <div className="flex items-center justify-between p-2.5 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                  <span>Submit Message</span>
                  <span className="px-2 py-0.5 rounded bg-[#0B0C10] border border-[#2B2F38] text-white">Enter</span>
                </div>
                <div className="flex items-center justify-between p-2.5 rounded-lg bg-[#171A21] border border-[#2B2F38]">
                  <span>Newline in Prompt Box</span>
                  <span className="px-2 py-0.5 rounded bg-[#0B0C10] border border-[#2B2F38] text-white">Shift + Enter</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
