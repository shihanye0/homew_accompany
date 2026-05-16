import { create } from 'zustand';
import type { User } from '../types/api';
import { login as loginApi, getCurrentUser } from '../api/auth';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  
  // Actions
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
  setUser: (user: User) => void;
  initAuth: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: false,

  // 初始化认证状态
  initAuth: async () => {
    const token = localStorage.getItem('access_token');
    if (!token) {
      return;
    }

    // 有token,验证其有效性
    set({ token, isLoading: true });
    try {
      const user = await getCurrentUser();
      set({
        user,
        isAuthenticated: true,
        isLoading: false,
      });
    } catch (error) {
      // Token无效,清除登录状态
      console.log('Token无效,清除登录状态');
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      set({
        user: null,
        token: null,
        isAuthenticated: false,
        isLoading: false,
      });
    }
  },

  login: async (username: string, password: string) => {
    set({ isLoading: true });
    try {
      const response = await loginApi({ username, password });
      
      // 先保存 token
      localStorage.setItem('access_token', response.access_token);
      
      // 更新 store 中的 token，确保后续请求能使用
      set({ token: response.access_token });
      
      // 等待一小段时间确保 localStorage 写入完成
      await new Promise(resolve => setTimeout(resolve, 100));
      
      // 获取用户信息
      const user = await getCurrentUser();
      localStorage.setItem('user', JSON.stringify(user));
      
      set({
        user,
        token: response.access_token,
        isAuthenticated: true,
        isLoading: false,
      });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    
    set({
      user: null,
      token: null,
      isAuthenticated: false,
    });
  },

  loadUser: async () => {
    const token = localStorage.getItem('access_token');
    if (!token) {
      return;
    }

    set({ isLoading: true });
    try {
      const user = await getCurrentUser();
      set({
        user,
        isAuthenticated: true,
        isLoading: false,
      });
    } catch (error) {
      // Token 无效，清除登录状态
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      set({
        user: null,
        token: null,
        isAuthenticated: false,
        isLoading: false,
      });
    }
  },

  setUser: (user: User) => {
    set({ user });
  },
}));
