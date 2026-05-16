// 格式化工具函数

/**
 * 格式化时长（秒）为可读字符串
 */
export const formatDuration = (seconds: number): string => {
  if (seconds < 60) {
    return `${seconds}秒`;
  }
  
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  
  if (hours > 0) {
    return `${hours}小时${minutes}分钟`;
  }
  
  return `${minutes}分钟`;
};

/**
 * 格式化日期时间（24小时制北京时间）
 * 服务器返回的已经是北京时间，直接显示即可
 */
export const formatDateTime = (dateString: string): string => {
  if (!dateString) return '';
  
  const date = new Date(dateString);
  
  // 使用24小时制格式化
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  
  return `${year}-${month}-${day} ${hours}:${minutes}`;
};

/**
 * 格式化日期
 */
export const formatDate = (dateString: string): string => {
  if (!dateString) return '';
  
  const date = new Date(dateString);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  
  return `${year}-${month}-${day}`;
};

/**
 * 格式化时间（24小时制）
 */
export const formatTime = (dateString: string): string => {
  if (!dateString) return '';
  
  const date = new Date(dateString);
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  
  return `${hours}:${minutes}`;
};

/**
 * 格式化专注度百分比
 */
export const formatFocusScore = (score: number): string => {
  return `${Math.round(score)}%`;
};

/**
 * 获取相对时间描述
 */
export const getRelativeTime = (dateString: string): string => {
  const date = new Date(dateString);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  
  const seconds = Math.floor(diff / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);
  
  if (seconds < 60) {
    return '刚刚';
  } else if (minutes < 60) {
    return `${minutes}分钟前`;
  } else if (hours < 24) {
    return `${hours}小时前`;
  } else if (days < 7) {
    return `${days}天前`;
  } else {
    return formatDate(dateString);
  }
};

// ============================================================================
// Response Validation and Sanitization Utilities
// ============================================================================

/**
 * 今日总结数据接口
 */
export interface TodaySummary {
  date: string;
  total_duration: number;
  avg_focus_score: number;
  total_sessions: number;
  total_alerts: number;
  alert_breakdown: Record<string, number>;
}

/**
 * 本周总结数据接口
 */
export interface WeekSummary {
  week_start: string;
  daily_data: Array<{
    date: string;
    total_duration: number;
    avg_focus_score: number;
    alert_count: number;
  }>;
  total_duration: number;
  avg_focus_score: number;
  efficiency_score?: number;
  health_score?: number;
}

/**
 * 日历数据接口
 */
export interface CalendarData {
  status: string;
  data: Array<{
    date: string;
    total_duration: number;
    avg_focus_score: number;
    session_count: number;
    has_data: boolean;
  }>;
}

/**
 * 限制数值在指定范围内
 */
function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

/**
 * 验证并清理今日总结数据
 */
export function validateTodaySummary(data: any): TodaySummary {
  try {
    const validated: TodaySummary = {
      date: data?.date || new Date().toISOString().split('T')[0],
      total_duration: Math.max(0, Number(data?.total_duration) || 0),
      avg_focus_score: clamp(Number(data?.avg_focus_score) || 0, 0, 100),
      total_sessions: Math.max(0, Number(data?.total_sessions) || 0),
      total_alerts: Math.max(0, Number(data?.total_alerts) || 0),
      alert_breakdown: data?.alert_breakdown || {},
    };

    // 验证失败时记录日志
    if (data?.total_duration < 0) {
      console.warn('[数据验证] total_duration 为负数，已重置为 0');
    }
    if (data?.avg_focus_score > 100) {
      console.warn('[数据验证] avg_focus_score 超过 100%，已限制为 100');
    }
    if (data?.avg_focus_score < 0) {
      console.warn('[数据验证] avg_focus_score 为负数，已重置为 0');
    }

    return validated;
  } catch (error) {
    console.error('[数据验证] 验证今日总结失败:', error);
    // 返回安全的默认值
    return {
      date: new Date().toISOString().split('T')[0],
      total_duration: 0,
      avg_focus_score: 0,
      total_sessions: 0,
      total_alerts: 0,
      alert_breakdown: {},
    };
  }
}

/**
 * 验证并清理本周总结数据
 */
export function validateWeekSummary(data: any): WeekSummary {
  try {
    const validated: WeekSummary = {
      week_start: data?.week_start || new Date().toISOString().split('T')[0],
      daily_data: Array.isArray(data?.daily_data) 
        ? data.daily_data.map((day: any) => ({
            date: day?.date || '',
            total_duration: Math.max(0, Number(day?.total_duration) || 0),
            avg_focus_score: clamp(Number(day?.avg_focus_score) || 0, 0, 100),
            alert_count: Math.max(0, Number(day?.alert_count) || 0),
          }))
        : [],
      total_duration: Math.max(0, Number(data?.total_duration) || 0),
      avg_focus_score: clamp(Number(data?.avg_focus_score) || 0, 0, 100),
    };

    // 验证失败时记录日志
    if (data?.total_duration < 0) {
      console.warn('[数据验证] week total_duration 为负数，已重置为 0');
    }
    if (data?.avg_focus_score > 100) {
      console.warn('[数据验证] week avg_focus_score 超过 100%，已限制为 100');
    }

    return validated;
  } catch (error) {
    console.error('[数据验证] 验证本周总结失败:', error);
    // 返回安全的默认值
    return {
      week_start: new Date().toISOString().split('T')[0],
      daily_data: [],
      total_duration: 0,
      avg_focus_score: 0,
    };
  }
}

/**
 * 验证并清理日历数据
 */
export function validateCalendarData(data: any): CalendarData {
  try {
    const validated: CalendarData = {
      status: data?.status || 'success',
      data: Array.isArray(data?.data)
        ? data.data.map((day: any) => ({
            date: day?.date || '',
            total_duration: Math.max(0, Number(day?.total_duration) || 0),
            avg_focus_score: clamp(Number(day?.avg_focus_score) || 0, 0, 100),
            session_count: Math.max(0, Number(day?.session_count) || 0),
            has_data: Boolean(day?.has_data),
          }))
        : [],
    };

    return validated;
  } catch (error) {
    console.error('[数据验证] 验证日历数据失败:', error);
    // 返回安全的默认值
    return {
      status: 'error',
      data: [],
    };
  }
}

/**
 * 检查数据是否为空（全为0）
 */
export function isEmptyData(summary: TodaySummary): boolean {
  return (
    summary.total_duration === 0 &&
    summary.avg_focus_score === 0 &&
    summary.total_sessions === 0 &&
    summary.total_alerts === 0
  );
}

/**
 * 检查本周数据是否为空
 */
export function isEmptyWeekData(summary: WeekSummary): boolean {
  return (
    summary.daily_data.length === 0 ||
    summary.total_duration === 0
  );
}
