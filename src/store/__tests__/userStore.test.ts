import { describe, it, expect, beforeEach } from 'vitest';
import { useUserStore } from '../userStore';

describe('userStore', () => {
  beforeEach(() => {
    useUserStore.setState({
      currentUser: null,
      users: [],
      isLoading: false,
      error: null,
    });
    localStorage.clear();
  });

  it('should initialize with no current user', () => {
    const state = useUserStore.getState();
    expect(state.currentUser).toBeNull();
  });

  it('should set current user on login', () => {
    const mockUser = {
      user_id: 'user_123',
      user_name: 'Sunny Raj',
      email: 'sunny@example.com',
      role: 'admin',
      is_active: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    useUserStore.getState().setCurrentUser(mockUser);
    expect(useUserStore.getState().currentUser?.user_id).toBe('user_123');
    expect(localStorage.getItem('agent_studio_user')).toBeTruthy();
  });

  it('should clear user on logout', () => {
    const mockUser = {
      user_id: 'user_123',
      user_name: 'Sunny Raj',
      email: 'sunny@example.com',
      is_active: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    useUserStore.getState().setCurrentUser(mockUser);
    useUserStore.getState().logout();
    expect(useUserStore.getState().currentUser).toBeNull();
    expect(localStorage.getItem('agent_studio_user')).toBeNull();
  });
});
