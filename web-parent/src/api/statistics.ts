import request, { fetchWithRetry } from '../utils/request';
import type { Statistics } from '../types/api';
import { validateTodaySummary, validateWeekSummary, validateCalendarData, type TodaySummary, type WeekSummary, type CalendarData } from '../utils/format';

/**
 * 获取统计数据
 */
export const getStatistics = (params: {
  user_id: number;
  start_date: string;
  end_date: string;
}): Promise<Statistics> => {
  return request.get('/api/v1/statistics/range', { params });
};

/**
 * 获取今日统计
 */
export const getTodayStatistics = (userId: number): Promise<Statistics> => {
  const today = new Date().toISOString().split('T')[0];
  return getStatistics({
    user_id: userId,
    start_date: today,
    end_date: today,
  });
};

/**
 * 获取本周统计
 */
export const getWeekStatistics = (userId: number): Promise<Statistics> => {
  const today = new Date();
  const weekStart = new Date(today);
  weekStart.setDate(today.getDate() - today.getDay());
  
  return getStatistics({
    user_id: userId,
    start_date: weekStart.toISOString().split('T')[0],
    end_date: today.toISOString().split('T')[0],
  });
};

/**
 * 获取月度数据
 */
export const getMonthData = (params: {
  user_id: number;
  year: number;
  month: number;
}): Promise<{
  daily_data: Array<{
    date: string;
    total_duration: number;
    avg_focus_score: number;
    session_count: number;
  }>;
}> => {
  return request.get('/api/v1/statistics/month', { params });
};

// ============================================================================
// New Statistics API Functions with Validation
// ============================================================================

/**
 * 获取孩子今日总结（带验证和重试）
 * @param childId 孩子ID
 * @returns 验证后的今日总结数据
 */
export const getTodaySummary = async (childId: number): Promise<TodaySummary> => {
  const response = await fetchWithRetry(
    () => request.get(`/api/v1/parent/children/${childId}/today-summary`)
  );
  
  return validateTodaySummary(response);
};

/**
 * 获取孩子本周总结（带验证和重试）
 * @param childId 孩子ID
 * @returns 验证后的本周总结数据
 */
export const getWeekSummary = async (childId: number): Promise<WeekSummary> => {
  const response = await fetchWithRetry(
    () => request.get(`/api/v1/parent/children/${childId}/week-summary`)
  );
  
  return validateWeekSummary(response);
};

/**
 * 获取孩子日历数据（带验证和重试）
 * @param childId 孩子ID
 * @param year 年份
 * @param month 月份 (1-12)
 * @returns 验证后的日历数据
 */
export const getCalendarData = async (
  childId: number,
  year: number,
  month: number
): Promise<CalendarData> => {
  const response = await fetchWithRetry(
    () => request.get(`/api/v1/parent/children/${childId}/calendar`, {
      params: { year, month }
    })
  );
  
  return validateCalendarData(response);
};
