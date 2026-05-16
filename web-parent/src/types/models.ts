// 数据模型类型定义

export interface RealtimeStatus {
  is_online: boolean;
  current_focus_score: number;
  current_posture: string;
  session_duration: number;
  recent_alerts: Alert[];
}

export interface Alert {
  id: number;
  type: string;
  message: string;
  timestamp: string;
  severity: 'low' | 'medium' | 'high';
}

export interface ChartData {
  date: string;
  value: number;
  label?: string;
}

export interface DailyStatistics {
  date: string;
  total_duration: number;
  avg_focus_score: number;
  alert_count: number;
}

export interface WeeklyTrend {
  week_start: string;
  daily_data: DailyStatistics[];
  total_duration: number;
  avg_focus_score: number;
}

export interface Message {
  id: number;
  from_user_id: number;
  to_user_id: number;
  message_type: string;
  content: string;
  is_read: boolean;
  is_delivered: boolean;
  created_at: string;
  read_at: string | null;
}
