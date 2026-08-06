import React, { useState, useRef } from 'react';
import { 
  Plus, 
  AtSign, 
  Hash, 
  Slash, 
  Paperclip, 
  Mic, 
  Image as ImageIcon, 
  Globe, 
  Send,
  X,
  Cpu,
  Loader2,
  CheckCircle2,
  AlertCircle
} from 'lucide-react';

import { logger } from '../services/logger';
import { AttachedFile } from '../services/types';

interface ClaudeInputBoxProps {
  onSendMessage: (message: string, files: AttachedFile[]) => void;
  attachedFiles: AttachedFile[];
  onRemoveFile: (index: number) => void;
  onAttachFileClick: () => void;
}

export const ClaudeInputBox: React.FC<ClaudeInputBoxProps> = ({
  onSendMessage,
  attachedFiles,
  onRemoveFile,
  onAttachFileClick,
}) => {
  const [text, setText] = useState('');
  const [isWebSearchActive, setIsWebSearchActive] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const isUploading = attachedFiles.some((f) => f.status === 'uploading');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (isUploading) return;
    if (!text.trim() && attachedFiles.length === 0) return;
    const isCmd = text.trim().startsWith('/');
    const cmdName = isCmd ? text.trim().split(' ')[0] : 'prompt_submit';
    logger.cmd(cmdName, { text: text.trim(), attachedFilesCount: attachedFiles.length });
    onSendMessage(text, attachedFiles);
    setText('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="p-4 border-t border-[#1f2937] bg-[#0b0c10]">
      <form onSubmit={handleSubmit} className="max-w-4xl mx-auto bg-[#111318] border border-[#2B2F38] rounded-2xl overflow-hidden shadow-2xl focus-within:border-indigo-500/60 transition-all">
        {/* Top Utility Trigger Bar */}
        <div className="px-4 py-2 border-b border-[#1f2937]/50 flex items-center gap-2 text-xs text-neutral-400">
          <button type="button" onClick={() => setText(prev => prev + ' +')} className="p-1 rounded hover:bg-[#171A21] hover:text-white transition-colors" title="Add context">
            <Plus className="w-3.5 h-3.5" />
          </button>
          <button type="button" onClick={() => setText(prev => prev + ' @')} className="p-1 rounded hover:bg-[#171A21] hover:text-white transition-colors" title="Mention Agent">
            <AtSign className="w-3.5 h-3.5" />
          </button>
          <button type="button" onClick={() => setText(prev => prev + ' #')} className="p-1 rounded hover:bg-[#171A21] hover:text-white transition-colors" title="Attach variable">
            <Hash className="w-3.5 h-3.5" />
          </button>
          <button type="button" onClick={() => setText(prev => prev + ' /')} className="p-1 rounded hover:bg-[#171A21] hover:text-white transition-colors" title="Slash commands">
            <Slash className="w-3.5 h-3.5" />
          </button>
          <div className="h-3 w-px bg-[#2B2F38] mx-1" />
          <span className="text-[10px] font-mono text-neutral-500">Claude-style Interactive Prompt Box</span>
        </div>

        {/* File Attachments Pills */}
        {attachedFiles.length > 0 && (
          <div className="px-4 pt-3 flex flex-wrap gap-2">
            {attachedFiles.map((file, idx) => (
              <div key={idx} className="flex items-center gap-2 bg-[#171A21] border border-[#2B2F38] rounded-lg px-2.5 py-1 text-xs text-neutral-300">
                {file.status === 'uploading' ? (
                  <Loader2 className="w-3.5 h-3.5 text-indigo-400 animate-spin" />
                ) : file.status === 'error' ? (
                  <AlertCircle className="w-3.5 h-3.5 text-red-400" />
                ) : (
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                )}
                <span className="truncate max-w-[150px]">{file.name}</span>
                <span className="text-[10px] text-neutral-500 font-mono">
                  {file.status === 'uploading' ? 'uploading...' : file.size}
                </span>
                <button type="button" onClick={() => onRemoveFile(idx)} className="text-neutral-500 hover:text-red-400">
                  <X className="w-3 h-3" />
                </button>
              </div>
            ))}
          </div>
        )}

        {/* Text Area */}
        <textarea
          ref={textareaRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type a message or instruction... (Shift+Enter for newline, Enter to send)"
          rows={2}
          className="w-full bg-transparent px-4 py-3 text-sm text-neutral-200 placeholder-neutral-500 focus:outline-none resize-none font-sans"
        />

        {/* Bottom Actions Bar */}
        <div className="px-3 py-2 border-t border-[#1f2937]/50 flex items-center justify-between">
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={onAttachFileClick}
              className="p-2 rounded-lg text-neutral-400 hover:text-white hover:bg-[#171A21] transition-colors"
              title="Attach File"
            >
              <Paperclip className="w-4 h-4" />
            </button>
            <button
              type="button"
              className="p-2 rounded-lg text-neutral-400 hover:text-white hover:bg-[#171A21] transition-colors"
              title="Voice Input"
            >
              <Mic className="w-4 h-4" />
            </button>
            <button
              type="button"
              className="p-2 rounded-lg text-neutral-400 hover:text-white hover:bg-[#171A21] transition-colors"
              title="Upload Image"
            >
              <ImageIcon className="w-4 h-4" />
            </button>
            <button
              type="button"
              onClick={() => setIsWebSearchActive(!isWebSearchActive)}
              className={`p-2 rounded-lg transition-colors flex items-center gap-1 text-xs font-medium ${
                isWebSearchActive ? 'bg-blue-500/15 text-blue-400 border border-blue-500/30' : 'text-neutral-400 hover:text-white hover:bg-[#171A21]'
              }`}
              title="Toggle Web Search Context"
            >
              <Globe className="w-4 h-4" />
            </button>
          </div>

          <div className="flex items-center gap-2">
            <div className="hidden sm:flex items-center gap-1 px-2 py-1 rounded-md bg-[#171A21] border border-[#2B2F38] text-[10px] font-mono text-purple-300">
              <Cpu className="w-3 h-3 text-purple-400" />
              <span>GPT-5</span>
            </div>

            <button
              type="submit"
              disabled={isUploading || (!text.trim() && attachedFiles.length === 0)}
              className="p-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white transition-all disabled:opacity-30 disabled:hover:bg-indigo-600 shadow-lg shadow-indigo-500/20"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};
