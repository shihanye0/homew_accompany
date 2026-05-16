// API 请求和响应类型定义

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface User {
  id: number;
  username: string;
  nickname?: string;
  email?: string;
  phone?: string;
  role?: 'student' | 'parent';
  created_at: string;
}

export interface ApiResponse<T = any> {
  code: number;
  message: string;
  data: T;
}

export interface Child {
  id: number;
  username: string;
  nickname?: string;
  email?: string;
  phone?: string;
  is_online: boolean;
  current_session?: Session;
  last_update?: string;
  realtime_focus?: number;
  average_focus?: number;
  current_posture?: string;
  posture_distribution?: Record<string, number>;
  focus_trend?: Array<{ timestamp: number; score: number }>;
  session_duration?: number;
  recent_alerts?: Array<{
    id: number;
    type: string;
    message: string;
    timestamp: string;
    severity: string;
  }>;
  // Object detection fields
  detected_objects?: string[];
  phone_detected?: boolean;
  phone_duration?: number;
}

export interface Session {
  id: number;
  user_id: number;
  start_time: string;
  end_time?: string;
  duration: number;
  avg_focus_score: number;
  total_alerts: number;
}

export interface Statistics {
  total_duration: number;
  avg_focus_score: number;
  total_sessions: number;
  total_alerts: number;
  alert_breakdown: Record<string, number>;
}
