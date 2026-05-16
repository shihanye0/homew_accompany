import request from '../utils/request';
import type { Child } from '../types/api';

/**
 * 绑定孩子账号
 */
export const bindChild = (childUsername: string) => {
  return request.post('/api/v1/parent/bind-child', { child_username: childUsername });
};

/**
 * 解绑孩子账号
 */
export const unbindChild = (childId: number) => {
  return request.delete(`/api/v1/parent/unbind-child/${childId}`);
};

/**
 * 获取孩子列表（家长端）
 */
export const getChildren = (): Promise<Child[]> => {
  return request.get('/api/v1/parent/children');
};

/**
 * 获取孩子当前状态
 */
export const getChildCurrentStatus = (childId: number) => {
  return request.get(`/api/v1/parent/children/${childId}/current-status`);
};

/**
 * 获取孩子今日总结
 */
export const getChildTodaySummary = (childId: number) => {
  return request.get(`/api/v1/parent/children/${childId}/today-summary`);
};

/**
 * 获取孩子本周总结
 */
export const getChildWeekSummary = (childId: number) => {
  return request.get(`/api/v1/parent/children/${childId}/week-summary`);
};

/**
 * 给孩子发送鼓励消息
 */
export const sendMessageToChild = (childId: number, message: string, messageType: string = 'text') => {
  return request.post(`/api/v1/parent/children/${childId}/send-message`, {
    message,
    message_type: messageType
  });
};

/**
 * 获取与孩子的消息记录
 */
export const getChildMessages = (childId: number, limit: number = 50) => {
  return request.get(`/api/v1/parent/children/${childId}/messages`, {
    params: { limit }
  });
};

/**
 * 获取孩子的学习日历数据
 */
export const getChildCalendar = (childId: number, year: number, month: number) => {
  return request.get(`/api/v1/parent/children/${childId}/calendar`, {
    params: { year, month }
  });
};

/**
 * 获取孩子的异常行为分析
 */
export const getChildBehaviorAnalysis = (childId: number, days: number = 7) => {
  return request.get(`/api/v1/parent/children/${childId}/behavior-analysis`, {
    params: { days }
  });
};

/**
 * 获取孩子的学习成就
 */
export const getChildAchievements = (childId: number) => {
  return request.get(`/api/v1/parent/children/${childId}/achievements`);
};

/**
 * 获取孩子的AI智能建议
 */
export const getChildAISuggestions = (childId: number) => {
  return request.get(`/api/v1/parent/children/${childId}/ai-suggestions`);
};
