import React, { useState, useEffect } from 'react';
import { useUserStore } from '../store/userStore';
import { api } from '../services/api';
import { User } from '../services/types';
import { Sparkles, User as UserIcon, Mail, Shield, ArrowRight, Users, CheckCircle2 } from 'lucide-react';

export const LoginScreen: React.FC = () => {
  const { setCurrentUser, setUsers, users } = useUserStore();
  const [activeTab, setActiveTab] = useState<'register' | 'select'>('register');
  
  // Form fields
  const [userName, setUserName] = useState('');
  const [email, setEmail] = useState('');
  const [role, setRole] = useState<'admin' | 'user'>('admin');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Load active users from backend
    api.getUsers().then((fetchedUsers) => {
      setUsers(fetchedUsers);
      if (fetchedUsers.length > 0) {
        setActiveTab('select');
      }
    }).catch((err) => {
      console.error('Failed to load users:', err);
    });
  }, [setUsers]);

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!userName.trim() || !email.trim()) {
      setError('Please enter both name and email.');
      return;
    }
    setError(null);
    setIsLoading(true);

    try {
      const user = await api.registerUser({
        user_name: userName.trim(),
        email: email.trim(),
        role: role,
      });
      setCurrentUser(user);
    } catch (err: any) {
      setError(err.message || 'Failed to authenticate user.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectUser = (user: User) => {
    setCurrentUser(user);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-4 relative overflow-hidden font-sans">
      {/* Background glow ambiance */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-indigo-600/20 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-purple-600/20 rounded-full blur-3xl pointer-events-none" />

      <div className="w-full max-w-md bg-slate-900/80 border border-slate-800 backdrop-blur-xl rounded-2xl p-8 shadow-2xl z-10 relative">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center p-3 bg-indigo-500/10 border border-indigo-500/20 rounded-2xl mb-4 text-indigo-400">
            <Sparkles className="w-8 h-8" />
          </div>
          <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Agent Studio</h1>
          <p className="text-slate-400 text-sm mt-1">Select or register your profile to start</p>
        </div>

        {/* Tab switcher */}
        <div className="flex bg-slate-950/60 p-1 rounded-xl mb-6 border border-slate-800/80">
          <button
            type="button"
            onClick={() => setActiveTab('select')}
            className={`flex-1 py-2 text-xs font-semibold rounded-lg transition-all flex items-center justify-center gap-1.5 ${
              activeTab === 'select'
                ? 'bg-indigo-600 text-white shadow'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Users className="w-3.5 h-3.5" />
            Existing Users
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('register')}
            className={`flex-1 py-2 text-xs font-semibold rounded-lg transition-all flex items-center justify-center gap-1.5 ${
              activeTab === 'register'
                ? 'bg-indigo-600 text-white shadow'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <UserIcon className="w-3.5 h-3.5" />
            New Profile
          </button>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-rose-500/10 border border-rose-500/20 rounded-xl text-rose-300 text-xs">
            {error}
          </div>
        )}

        {/* Tab Content: Existing Users list */}
        {activeTab === 'select' ? (
          <div className="space-y-3 max-h-64 overflow-y-auto pr-1">
            {users.length === 0 ? (
              <div className="text-center py-6 text-slate-500 text-xs">
                No active users found. Create a new profile below!
              </div>
            ) : (
              users.map((u) => (
                <button
                  key={u.user_id}
                  onClick={() => handleSelectUser(u)}
                  className="w-full flex items-center justify-between p-3.5 bg-slate-800/40 hover:bg-indigo-950/40 border border-slate-800 hover:border-indigo-500/40 rounded-xl transition-all text-left group"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-9 h-9 rounded-lg bg-indigo-500/20 border border-indigo-500/30 text-indigo-300 flex items-center justify-center font-bold text-sm">
                      {u.user_name.charAt(0).toUpperCase()}
                    </div>
                    <div>
                      <div className="text-sm font-semibold text-slate-200 group-hover:text-indigo-300 transition-colors">
                        {u.user_name}
                      </div>
                      <div className="text-xs text-slate-400">{u.email}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-slate-800 text-slate-400">
                      {u.role || 'user'}
                    </span>
                    <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-indigo-400 transition-colors" />
                  </div>
                </button>
              ))
            )}
          </div>
        ) : (
          /* Tab Content: Register Form */
          <form onSubmit={handleRegister} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">User Name</label>
              <div className="relative">
                <UserIcon className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                <input
                  type="text"
                  placeholder="e.g. Sunny Raj"
                  value={userName}
                  onChange={(e) => setUserName(e.target.value)}
                  className="w-full pl-9 pr-4 py-2.5 bg-slate-950/70 border border-slate-800 focus:border-indigo-500/60 focus:ring-1 focus:ring-indigo-500/60 rounded-xl text-xs text-slate-100 placeholder-slate-500 outline-none transition-all"
                  required
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                <input
                  type="email"
                  placeholder="sunny@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-9 pr-4 py-2.5 bg-slate-950/70 border border-slate-800 focus:border-indigo-500/60 focus:ring-1 focus:ring-indigo-500/60 rounded-xl text-xs text-slate-100 placeholder-slate-500 outline-none transition-all"
                  required
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">Role</label>
              <div className="relative">
                <Shield className="w-4 h-4 text-slate-500 absolute left-3 top-3" />
                <select
                  value={role}
                  onChange={(e) => setRole(e.target.value as 'admin' | 'user')}
                  className="w-full pl-9 pr-4 py-2.5 bg-slate-950/70 border border-slate-800 focus:border-indigo-500/60 focus:ring-1 focus:ring-indigo-500/60 rounded-xl text-xs text-slate-100 outline-none transition-all appearance-none cursor-pointer"
                >
                  <option value="admin">Admin</option>
                  <option value="user">User</option>
                </select>
              </div>
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full mt-2 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white font-semibold rounded-xl text-xs transition-all shadow-lg shadow-indigo-600/25 flex items-center justify-center gap-2"
            >
              {isLoading ? (
                'Authenticating...'
              ) : (
                <>
                  Enter Agent Studio
                  <CheckCircle2 className="w-4 h-4" />
                </>
              )}
            </button>
          </form>
        )}
      </div>
    </div>
  );
};
