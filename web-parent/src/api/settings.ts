import request from '../utils/request';

/**
 * 设置接口类型定义
 */
export interface UserSettings {
  id: number;
  user_id: number;
  // 通知设置
  alert_threshold: number;
  focus_threshold: number;
  enable_sound: boolean;
  enable_desktop_notification: boolean;
  enable_email: boolean;
  // 提醒设置
  study_duration_reminder: number;
  break_reminder: number;
  posture_reminder: boolean;
  // 显示偏好
  theme: string;
  language: string;
  timezone: string;
  // 扩展设置
  extra_settings?: Record<string, any>;
  // 时间戳
  created_at: string;
  updated_at: string;
}

export interface SettingsUpdateRequest {
  // 通知设置
  alert_threshold?: number;
  focus_threshold?: number;
  enable_sound?: boolean;
  enable_desktop_notification?: boolean;
  enable_email?: boolean;
  // 提醒设置
  study_duration_reminder?: number;
  break_reminder?: number;
  posture_reminder?: boolean;
  // 显示偏好
  theme?: string;
  language?: string;
  timezone?: string;
  // 扩展设置
  extra_settings?: Record<string, any>;
}

/**
 * 月度目标
 */
export interface MonthlyGoal {
  year: number;
  month: number;
  target_hours: number;
  target_days: number;
  target_focus_score?: number;
  current_hours: number;
  current_days: number;
  current_focus_score: number;
  progress_hours: number;
  progress_days: number;
}

export interface MonthlyGoalUpdateRequest {
  year: number;
  month: number;
  target_hours?: number;
  target_days?: number;
  target_focus_score?: number;
}

/**
 * 获取当前用户设置
 */
export const getSettings = (): Promise<UserSettings> => {
  return request.get('/api/v1/settings/');
};

/**
 * 更新当前用户设置
 */
export const updateSettings = (data: SettingsUpdateRequest): Promise<UserSettings> => {
  return request.put('/api/v1/settings/', data);
};

/**
 * 重置设置为默认值
 */
export const resetSettings = (): Promise<UserSettings> => {
  return request.post('/api/v1/settings/reset');
};

/**
 * 获取孩子的月度目标
 */
export const getMonthlyGoal = (childId: number, year: number, month: number): Promise<MonthlyGoal> => {
  return request.get(`/api/v1/settings/monthly-goal/${childId}`, { params: { year, month } });
};

/**
 * 设置孩子的月度目标
 */
export const setMonthlyGoal = (childId: number, data: MonthlyGoalUpdateRequest): Promise<MonthlyGoal> => {
  return request.put(`/api/v1/settings/monthly-goal/${childId}`, data);
};
