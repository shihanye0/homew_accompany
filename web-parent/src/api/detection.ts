import request from '../utils/request';
import { fetchWithRetry } from '../utils/request';
import type { CurrentDetection, DetectionResult } from '../types/detection';

/**
 * 获取孩子当前检测状态
 */
export const getCurrentDetection = async (childId: number): Promise<CurrentDetection> => {
  const response = await fetchWithRetry(
    () => request.get(`/api/v1/detection/current/${childId}`)
  );
  return response.data as CurrentDetection;
};

/**
 * 获取孩子检测历史记录
 */
export const getDetectionHistory = async (
  childId: number,
  date: string
): Promise<DetectionResult[]> => {
  const response = await fetchWithRetry(
    () => request.get(`/api/v1/detection/history/${childId}`, {
      params: { date }
    })
  );
  return (response.data as DetectionResult[]) || [];
};

/**
 * 获取今日物品使用统计
 */
export const getTodayObjectStats = async (childId: number): Promise<Record<string, number>> => {
  const today = new Date().toISOString().split('T')[0];
  const history = await getDetectionHistory(childId, today);
  
  // 统计各物品出现次数
  const counts: Record<string, number> = {};
  history.forEach(item => {
    item.detected_objects.forEach(obj => {
      counts[obj] = (counts[obj] || 0) + 1;
    });
  });
  
  return counts;
};

/**
 * 获取指定日期范围的物品使用统计
 */
export const getObjectStatsRange = async (
  childId: number,
  startDate: string,
  endDate: string
): Promise<Record<string, number>> => {
  const response = await fetchWithRetry(
    () => request.get(`/api/v1/detection/stats/${childId}`, {
      params: { start_date: startDate, end_date: endDate }
    })
  );
  return (response.data as Record<string, number>) || {};
};
