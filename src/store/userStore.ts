import { create } from 'zustand';
import { User, UserPayload } from '../services/types';

interface UserState {
  currentUser: User | null;
  users: User[];
  isLoading: boolean;
  error: string | null;
  setCurrentUser: (user: User | null) => void;
  setUsers: (users: User[]) => void;
  logout: () => void;
  loadStoredUser: () => void;
}

export const useUserStore = create<UserState>((set) => ({
  currentUser: null,
  users: [],
  isLoading: false,
  error: null,
  setCurrentUser: (user) => {
    if (user) {
      localStorage.setItem('agent_studio_user', JSON.stringify(user));
    } else {
      localStorage.removeItem('agent_studio_user');
    }
    set({ currentUser: user });
  },
  setUsers: (users) => set({ users }),
  logout: () => {
    localStorage.removeItem('agent_studio_user');
    set({ currentUser: null });
  },
  loadStoredUser: () => {
    try {
      const stored = localStorage.getItem('agent_studio_user');
      if (stored) {
        set({ currentUser: JSON.parse(stored) });
      }
    } catch (e) {
      console.error('Failed to parse stored user from localStorage:', e);
    }
  },
}));
