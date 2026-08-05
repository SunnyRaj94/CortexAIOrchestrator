import React, { useState, useRef, useEffect } from 'react';
import { 
  User, 
  Settings, 
  Key, 
  Palette, 
  Keyboard, 
  Info, 
  LogOut,
  ChevronUp
} from 'lucide-react';
import { useUserStore } from '../store/userStore';

interface SidebarProfileMenuProps {
  userName: string;
}

export const SidebarProfileMenu: React.FC<SidebarProfileMenuProps> = ({ userName }) => {
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const { logout } = useUserStore();

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className="relative" ref={menuRef}>
      {isOpen && (
        <div className="absolute bottom-full left-0 mb-2 w-56 bg-[#111318] border border-[#2B2F38] rounded-xl shadow-2xl py-1.5 z-50 text-xs font-sans text-neutral-300 backdrop-blur-md animate-fade-in">
          <div className="px-3 py-2 border-b border-[#2B2F38] mb-1">
            <div className="font-semibold text-white tracking-wide">{userName}</div>
            <div className="text-[10px] text-neutral-500 font-mono">Developer Role</div>
          </div>

          <button 
            onClick={() => setIsOpen(false)}
            className="w-full px-3 py-1.5 flex items-center gap-2.5 hover:bg-[#171A21] hover:text-white transition-colors text-left"
          >
            <User className="w-3.5 h-3.5 text-neutral-400" />
            <span>Profile</span>
          </button>

          <button 
            onClick={() => setIsOpen(false)}
            className="w-full px-3 py-1.5 flex items-center gap-2.5 hover:bg-[#171A21] hover:text-white transition-colors text-left"
          >
            <Settings className="w-3.5 h-3.5 text-neutral-400" />
            <span>Preferences</span>
          </button>

          <button 
            onClick={() => setIsOpen(false)}
            className="w-full px-3 py-1.5 flex items-center gap-2.5 hover:bg-[#171A21] hover:text-white transition-colors text-left"
          >
            <Key className="w-3.5 h-3.5 text-neutral-400" />
            <span>API Keys</span>
          </button>

          <button 
            onClick={() => setIsOpen(false)}
            className="w-full px-3 py-1.5 flex items-center gap-2.5 hover:bg-[#171A21] hover:text-white transition-colors text-left"
          >
            <Palette className="w-3.5 h-3.5 text-neutral-400" />
            <span>Theme</span>
          </button>

          <button 
            onClick={() => setIsOpen(false)}
            className="w-full px-3 py-1.5 flex items-center gap-2.5 hover:bg-[#171A21] hover:text-white transition-colors text-left"
          >
            <Keyboard className="w-3.5 h-3.5 text-neutral-400" />
            <span>Keyboard Shortcuts</span>
          </button>

          <button 
            onClick={() => setIsOpen(false)}
            className="w-full px-3 py-1.5 flex items-center gap-2.5 hover:bg-[#171A21] hover:text-white transition-colors text-left"
          >
            <Info className="w-3.5 h-3.5 text-neutral-400" />
            <span>About</span>
          </button>

          <div className="border-t border-[#2B2F38] my-1" />

          <button 
            onClick={() => {
              setIsOpen(false);
              logout();
            }}
            className="w-full px-3 py-1.5 flex items-center gap-2.5 hover:bg-red-500/10 text-red-400 hover:text-red-300 transition-colors text-left"
          >
            <LogOut className="w-3.5 h-3.5 text-red-400" />
            <span>Sign Out</span>
          </button>
        </div>
      )}

      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between p-2 rounded-lg hover:bg-[#171A21] border border-transparent hover:border-[#2B2F38] transition-all group"
      >
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-7 h-7 rounded-full bg-indigo-600/30 border border-indigo-500/40 text-indigo-300 flex items-center justify-center font-bold text-xs uppercase flex-shrink-0">
            {userName.charAt(0)}
          </div>
          <span className="truncate text-xs font-medium text-neutral-200 group-hover:text-white">
            {userName}
          </span>
        </div>
        <ChevronUp className={`w-3.5 h-3.5 text-neutral-500 transition-transform ${isOpen ? 'rotate-180 text-white' : ''}`} />
      </button>
    </div>
  );
};
