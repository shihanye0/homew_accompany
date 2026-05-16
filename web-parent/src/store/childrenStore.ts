import { create } from 'zustand';
import type { Child } from '../types/api';
import { getChildren } from '../api/children';

interface ChildrenState {
  children: Child[];
  selectedChildId: number | null;
  isLoading: boolean;
  ws: WebSocket | null;

  // Actions
  loadChildren: () => Promise<void>;
  selectChild: (childId: number | null) => void;
  getSelectedChild: () => Child | null;
  connectWebSocket: (token: string) => void;
  disconnectWebSocket: () => void;
  updateChildStatus: (childId: number, isOnline: boolean) => void;
}

// 重连计数器（闭包外，跨调用保持）
let _wsRetryCount = 0;

export const useChildrenStore = create<ChildrenState>((set, get) => ({
  children: [],
  selectedChildId: null,
  isLoading: false,
  ws: null,

  loadChildren: async () => {
    set({ isLoading: true });
    try {
      const children = await getChildren();
      const state = get();
      const currentSelectedId = state.selectedChildId;
      const childIds = children.map((c: Child) => c.id);
      const shouldResetSelection = !currentSelectedId || !childIds.includes(currentSelectedId);

      set({
        children,
        isLoading: false,
        selectedChildId: shouldResetSelection
          ? (children.length > 0 ? children[0].id : null)
          : currentSelectedId,
      });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  selectChild: (childId: number | null) => {
    set({ selectedChildId: childId });
  },

  getSelectedChild: () => {
    const { children, selectedChildId } = get();
    return children.find(child => child.id === selectedChildId) || null;
  },

  connectWebSocket: (token: string) => {
    const { ws } = get();

    // 如果已有活跃连接，跳过
    if (ws && ws.readyState === WebSocket.OPEN) {
      return;
    }

    // 如果有旧连接，先关闭
    if (ws) {
      ws.close();
    }

    const userStr = localStorage.getItem('user');
    if (!userStr) {
      return;
    }

    const user = JSON.parse(userStr);
    const parentId = user.id;

    if (!parentId || parentId <= 0) {
      return;
    }

    const wsUrl = `ws://localhost:8000/api/v1/ws/parent/${parentId}?token=${token}`;

    try {
      const newWs = new WebSocket(wsUrl);

      newWs.onopen = () => {
        _wsRetryCount = 0; // 重置重连计数

        // 启动心跳
        const heartbeatInterval = setInterval(() => {
          if (newWs.readyState === WebSocket.OPEN) {
            newWs.send(JSON.stringify({ type: 'ping' }));
          }
        }, 30000);

        (newWs as any).heartbeatInterval = heartbeatInterval;
      };

      newWs.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);

          if (message.type === 'child_status_update') {
            const data = message.data;
            set((state) => ({
              children: state.children.map((child) =>
                child.id === data.child_id
                  ? {
                      ...child,
                      is_online: data.is_online,
                      realtime_focus: data.realtime_focus,
                      average_focus: data.average_focus,
                      current_posture: data.current_posture,
                      posture_distribution: data.posture_distribution,
                      focus_trend: data.focus_trend,
                      session_duration: data.session_duration,
                      recent_alerts: data.recent_alerts || [],
                      last_update: data.timestamp
                    }
                  : child
              ),
            }));
          } else if (message.type === 'detection_update') {
            const data = message.data;
            set((state) => ({
              children: state.children.map((child) =>
                child.id === data.child_id
                  ? {
                      ...child,
                      detected_objects: data.objects || [],
                      phone_detected: data.phone_detected || false,
                      phone_duration: data.phone_duration || 0,
                      focus_score: data.focus_score,
                      last_update: data.timestamp || new Date().toISOString()
                    }
                  : child
              ),
            }));
          } else if (message.type === 'child_session_ended') {
            const data = message.data;
            set((state) => ({
              children: state.children.map((child) =>
                child.id === data.child_id
                  ? { ...child, is_online: false, session_duration: 0 }
                  : child
              ),
            }));
          } else if (message.type === 'pong') {
            // 心跳响应，静默处理
          }
        } catch (error) {
          // 静默处理消息解析错误
        }
      };

      newWs.onerror = () => {
        // WebSocket 错误处理
      };

      newWs.onclose = () => {
        // 清理心跳定时器
        const interval = (newWs as any).heartbeatInterval;
        if (interval) {
          clearInterval(interval);
        }

        // 指数退避重连：5s → 7.5s → 11.25s → ... → max 30s
        const delay = Math.min(5000 * Math.pow(1.5, _wsRetryCount), 30000);
        _wsRetryCount++;

        setTimeout(() => {
          const currentWs = get().ws;
          if (!currentWs || currentWs.readyState === WebSocket.CLOSED) {
            get().connectWebSocket(token);
          }
        }, delay);
      };

      set({ ws: newWs });
    } catch (err) {
      // 创建连接失败，静默处理
    }
  },

  disconnectWebSocket: () => {
    const { ws } = get();
    if (ws) {
      // 清理心跳定时器
      const interval = (ws as any).heartbeatInterval;
      if (interval) {
        clearInterval(interval);
      }
      ws.close();
      set({ ws: null });
    }
    _wsRetryCount = 0;
  },

  updateChildStatus: (childId: number, isOnline: boolean) => {
    set((state) => ({
      children: state.children.map((child) =>
        child.id === childId ? { ...child, is_online: isOnline } : child
      ),
    }));
  },
}));
