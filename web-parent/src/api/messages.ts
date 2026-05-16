import request from '@/utils/request';
import type { Message } from '@/types/models';

/**
 * 获取孩子的消息历史
 */
export async function getChildMessages(childId: number): Promise<Message[]> {
  return request.get(`/api/v1/parent/children/${childId}/messages`);
}

/**
 * 发送消息给孩子
 */
export async function sendMessage(
  childId: number,
  content: string,
  messageType: string = 'parent_reminder'
): Promise<Message> {
  return request.post(`/api/v1/parent/children/${childId}/send-message`, {
    message: content,  // 修复: API期望的字段名是 message 而不是 content
    message_type: messageType
  });
}
