"""
SSE连接管理器 — 已废弃

已被 WebSocket 统一推送替代。
消息推送现在通过 app.api.v1.websocket.connection_manager 处理。
此文件保留仅作参考，计划在后续版本移除。
"""
import asyncio
import time
from typing import Dict, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class SSEConnectionManager:
    """管理所有活跃的SSE连接"""
    
    def __init__(self):
        # 用户ID -> 事件队列列表的映射
        self.active_connections: Dict[int, List[asyncio.Queue]] = {}
        # 连接创建时间跟踪
        self.connection_times: Dict[int, List[datetime]] = {}
        # 清理任务
        self._cleanup_task = None
        
    async def connect(self, user_id: int) -> asyncio.Queue:
        """
        为用户创建新的事件队列
        
        Args:
            user_id: 用户ID
            
        Returns:
            asyncio.Queue: 事件队列
        """
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
            self.connection_times[user_id] = []
        
        # 创建新队列
        queue = asyncio.Queue(maxsize=100)
        self.active_connections[user_id].append(queue)
        self.connection_times[user_id].append(datetime.utcnow())
        
        logger.info(f"SSE连接已建立 - 用户ID: {user_id}, 活跃连接数: {len(self.active_connections[user_id])}")
        
        return queue
    
    async def disconnect(self, user_id: int, queue: asyncio.Queue):
        """
        断开连接并清理队列
        
        Args:
            user_id: 用户ID
            queue: 要断开的队列
        """
        if user_id in self.active_connections:
            try:
                index = self.active_connections[user_id].index(queue)
                self.active_connections[user_id].remove(queue)
                if index < len(self.connection_times[user_id]):
                    self.connection_times[user_id].pop(index)
                
                # 如果用户没有活跃连接了,清理映射
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
                    del self.connection_times[user_id]
                
                logger.info(f"SSE连接已断开 - 用户ID: {user_id}")
            except (ValueError, IndexError) as e:
                logger.warning(f"断开连接时出错 - 用户ID: {user_id}, 错误: {e}")
    
    async def broadcast_to_user(self, user_id: int, event: dict):
        """
        向特定用户的所有连接广播事件
        
        Args:
            user_id: 用户ID
            event: 事件数据,格式: {"type": "event_type", "data": {...}}
        """
        if user_id not in self.active_connections:
            logger.debug(f"用户 {user_id} 没有活跃的SSE连接")
            return
        
        # 向所有连接发送事件
        failed_queues = []
        for queue in self.active_connections[user_id]:
            try:
                # 使用超时避免阻塞
                await asyncio.wait_for(
                    queue.put(event), 
                    timeout=1.0
                )
            except asyncio.TimeoutError:
                # 队列已满,标记为失败
                logger.warning(f"队列已满,无法发送事件到用户 {user_id}")
                failed_queues.append(queue)
            except Exception as e:
                logger.error(f"发送事件失败 - 用户ID: {user_id}, 错误: {e}")
                failed_queues.append(queue)
        
        # 清理失败的队列
        for queue in failed_queues:
            await self.disconnect(user_id, queue)
    
    async def cleanup_stale_connections(self):
        """
        定期清理无响应的连接
        每5分钟检查一次,清理超过5分钟没有心跳响应的连接
        """
        while True:
            try:
                await asyncio.sleep(300)  # 每5分钟检查一次
                
                current_time = datetime.utcnow()
                stale_connections = []
                
                # 检查所有连接
                for user_id, times in self.connection_times.items():
                    for i, conn_time in enumerate(times):
                        # 如果连接超过5分钟没有活动,标记为过期
                        if (current_time - conn_time).total_seconds() > 300:
                            if user_id in self.active_connections and i < len(self.active_connections[user_id]):
                                stale_connections.append((user_id, self.active_connections[user_id][i]))
                
                # 清理过期连接
                for user_id, queue in stale_connections:
                    logger.info(f"清理过期SSE连接 - 用户ID: {user_id}")
                    await self.disconnect(user_id, queue)
                
                if stale_connections:
                    logger.info(f"已清理 {len(stale_connections)} 个过期SSE连接")
                    
            except Exception as e:
                logger.error(f"清理过期连接时出错: {e}")
    
    def start_cleanup_task(self):
        """启动清理任务"""
        if self._cleanup_task is None:
            self._cleanup_task = asyncio.create_task(self.cleanup_stale_connections())
            logger.info("SSE清理任务已启动")
    
    def stop_cleanup_task(self):
        """停止清理任务"""
        if self._cleanup_task is not None:
            self._cleanup_task.cancel()
            self._cleanup_task = None
            logger.info("SSE清理任务已停止")
    
    def get_connection_count(self, user_id: int = None) -> int:
        """
        获取连接数
        
        Args:
            user_id: 用户ID,如果为None则返回总连接数
            
        Returns:
            int: 连接数
        """
        if user_id is not None:
            return len(self.active_connections.get(user_id, []))
        else:
            return sum(len(queues) for queues in self.active_connections.values())
    
    def get_active_users(self) -> List[int]:
        """
        获取所有有活跃连接的用户ID列表
        
        Returns:
            List[int]: 用户ID列表
        """
        return list(self.active_connections.keys())


# 全局SSE连接管理器实例
sse_manager = SSEConnectionManager()
