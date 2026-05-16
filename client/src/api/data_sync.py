"""
数据同步管理器模块
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from api.http_client import APIClient
from data.local_db import LocalDatabase

# 配置日志
logger = logging.getLogger(__name__)


class DataSyncManager:
    """数据同步管理器类"""
    
    def __init__(self, api_client: APIClient, local_db: Optional[LocalDatabase] = None):
        """
        初始化数据同步管理器
        
        Args:
            api_client: API客户端
            local_db: 本地数据库（可选，可以后续设置）
        """
        self.api_client = api_client
        self.local_db = local_db
        
        # 同步配置
        self.batch_size = 100  # 每批上传数量
        self.max_retries = 3  # 最大重试次数
        
        # 同步状态
        self.is_syncing = False
        self.last_sync_time: Optional[datetime] = None
    
    def check_network(self) -> bool:
        """
        检查网络连接状态

        【性能优化】使用HTTP请求检查网络，而非直连Google DNS
        - 尊重系统代理设置
        - 更准确的连接检测
        - 避免DNS污染问题

        Returns:
            是否有网络连接
        """
        try:
            import urllib.request
            # 尝试连接配置的服务器根路径
            # 使用较短的超时避免阻塞
            url = f"http://{self.api_client.base_url.replace('http://', '').replace('https://', '')}"
            urllib.request.urlopen(url, timeout=3)
            return True
        except Exception:
            # 如果无法连接服务器，尝试备用方案
            try:
                import urllib.request
                # 使用百度作为备用检查
                urllib.request.urlopen("http://www.baidu.com", timeout=3)
                return True
            except Exception:
                return False
    
    async def sync_all(self) -> Dict[str, Any]:
        """
        同步所有未同步的数据
        
        Returns:
            同步结果字典
        """
        if self.is_syncing:
            logger.warning("同步正在进行中，跳过本次同步")
            return {"status": "skipped", "message": "同步正在进行中"}
        
        if not self.local_db:
            logger.error("本地数据库未初始化")
            return {"status": "failed", "message": "本地数据库未初始化"}
        
        # 检查网络
        if not self.check_network():
            logger.warning("网络不可用，跳过同步")
            return {"status": "failed", "message": "网络不可用"}
        
        self.is_syncing = True
        
        try:
            result = {
                "status": "success",
                "sessions": {"total": 0, "synced": 0, "failed": 0},
                "events": {"total": 0, "synced": 0, "failed": 0},
                "focus_records": {"total": 0, "synced": 0, "failed": 0}
            }
            
            # 同步会话数据
            sessions_result = await self.sync_sessions()
            result["sessions"] = sessions_result
            
            # 同步事件数据
            events_result = await self.sync_events()
            result["events"] = events_result
            
            # 同步专注度记录
            focus_result = await self.sync_focus_records()
            result["focus_records"] = focus_result
            
            # 更新最后同步时间
            self.last_sync_time = datetime.now()
            
            logger.info(f"数据同步完成: {result}")
            return result
        
        except Exception as e:
            logger.error(f"数据同步失败: {e}")
            return {"status": "error", "message": str(e)}
        
        finally:
            self.is_syncing = False
    
    async def sync_sessions(self) -> Dict[str, int]:
        """
        同步学习会话数据
        
        Returns:
            同步结果统计
        """
        # 获取未同步的会话
        unsynced_sessions = self.local_db.get_unsynced_sessions()
        
        total = len(unsynced_sessions)
        synced = 0
        failed = 0
        
        if total == 0:
            logger.info("没有需要同步的会话数据")
            return {"total": 0, "synced": 0, "failed": 0}
        
        logger.info(f"开始同步 {total} 个会话...")
        
        # 分批上传
        for i in range(0, total, self.batch_size):
            batch = unsynced_sessions[i:i + self.batch_size]
            
            # 准备批量数据
            sessions_data = []
            for session in batch:
                sessions_data.append({
                    "local_session_id": session["local_session_id"],
                    "user_id": session["user_id"],
                    "start_time": session["start_time"],
                    "end_time": session["end_time"],
                    "duration": session["duration"],
                    "focus_score": session["focus_score"]
                })
            
            # 上传批量数据
            result = await self._upload_sessions_batch(sessions_data)

            if result["success"]:
                # 回写server_session_id映射
                mappings = result["mappings"]
                for session in batch:
                    local_id = session["local_session_id"]
                    server_id = mappings.get(local_id)

                    # 传入server_session_id
                    self.local_db.mark_session_synced(session["id"], server_id)

                synced += len(batch)
                logger.info(f"成功同步 {len(batch)} 个会话，映射 {len(mappings)} 个ID")
            else:
                failed += len(batch)
                logger.error(f"同步 {len(batch)} 个会话失败")
        
        return {"total": total, "synced": synced, "failed": failed}
    
    async def sync_events(self) -> Dict[str, int]:
        """
        同步行为事件数据
        
        Returns:
            同步结果统计
        """
        # 获取未同步的事件
        unsynced_events = self.local_db.get_unsynced_events()
        
        total = len(unsynced_events)
        synced = 0
        failed = 0
        
        if total == 0:
            logger.info("没有需要同步的事件数据")
            return {"total": 0, "synced": 0, "failed": 0}
        
        logger.info(f"开始同步 {total} 个事件...")
        
        # 分批上传
        for i in range(0, total, self.batch_size):
            batch = unsynced_events[i:i + self.batch_size]
            
            # 准备批量数据
            events_data = []
            for event in batch:
                events_data.append({
                    "session_id": event["session_id"],
                    "event_type": event["event_type"],
                    "severity": event["severity"],
                    "duration": event["duration"],
                    "timestamp": event["timestamp"]
                })
            
            # 上传批量数据
            success = await self._upload_events_batch(events_data)
            
            if success:
                # 标记为已同步
                for event in batch:
                    self.local_db.mark_event_synced(event["id"])
                synced += len(batch)
                logger.info(f"成功同步 {len(batch)} 个事件")
            else:
                failed += len(batch)
                logger.error(f"同步 {len(batch)} 个事件失败")
        
        return {"total": total, "synced": synced, "failed": failed}
    
    async def sync_focus_records(self) -> Dict[str, int]:
        """
        同步专注度记录数据
        
        Returns:
            同步结果统计
        """
        # 获取未同步的专注度记录
        unsynced_records = self.local_db.get_unsynced_focus_records()
        
        total = len(unsynced_records)
        synced = 0
        failed = 0
        
        if total == 0:
            logger.info("没有需要同步的专注度记录")
            return {"total": 0, "synced": 0, "failed": 0}
        
        logger.info(f"开始同步 {total} 个专注度记录...")
        
        # 分批上传
        for i in range(0, total, self.batch_size):
            batch = unsynced_records[i:i + self.batch_size]
            
            # 准备批量数据
            focus_data = []
            for record in batch:
                focus_data.append({
                    "session_id": record["session_id"],
                    "focus_score": record["focus_score"],
                    "timestamp": record["timestamp"]
                })
            
            # 上传批量数据
            success = await self._upload_focus_batch(focus_data)
            
            if success:
                # 标记为已同步
                for record in batch:
                    self.local_db.mark_focus_record_synced(record["id"])
                synced += len(batch)
                logger.info(f"成功同步 {len(batch)} 个专注度记录")
            else:
                failed += len(batch)
                logger.error(f"同步 {len(batch)} 个专注度记录失败")
        
        return {"total": total, "synced": synced, "failed": failed}
    
    async def _upload_sessions_batch(self, sessions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        批量上传会话数据

        Args:
            sessions: 会话数据列表

        Returns:
            {"success": bool, "mappings": {local_session_id: server_session_id}}
        """
        for retry in range(self.max_retries):
            try:
                response = await self.api_client.post(
                    "/api/v1/sessions/batch",
                    json={"sessions": sessions}
                )

                if response and response.get("status") == "success":
                    # 提取local_session_id → server_session_id映射
                    mappings = {}
                    for item in response.get("sessions", []):
                        local_id = item.get("local_session_id")
                        server_id = item.get("server_session_id")
                        if local_id and server_id:
                            mappings[local_id] = server_id

                    return {"success": True, "mappings": mappings}

                logger.warning(f"上传会话批次失败，重试 {retry + 1}/{self.max_retries}")

            except Exception as e:
                logger.error(f"上传会话批次异常: {e}")
                if retry < self.max_retries - 1:
                    await asyncio.sleep(2 ** retry)  # 指数退避

        return {"success": False, "mappings": {}}
    
    async def _upload_events_batch(self, events: List[Dict[str, Any]]) -> bool:
        """
        批量上传事件数据
        
        Args:
            events: 事件数据列表
            
        Returns:
            是否上传成功
        """
        for retry in range(self.max_retries):
            try:
                response = await self.api_client.post(
                    "/api/v1/sessions/events/batch",
                    json={"events": events}
                )
                
                if response and response.get("status") == "success":
                    return True
                
                logger.warning(f"上传事件批次失败，重试 {retry + 1}/{self.max_retries}")
            
            except Exception as e:
                logger.error(f"上传事件批次异常: {e}")
                if retry < self.max_retries - 1:
                    await asyncio.sleep(2 ** retry)  # 指数退避
        
        return False
    
    async def _upload_focus_batch(self, focus_records: List[Dict[str, Any]]) -> bool:
        """
        批量上传专注度记录
        
        Args:
            focus_records: 专注度记录列表
            
        Returns:
            是否上传成功
        """
        for retry in range(self.max_retries):
            try:
                response = await self.api_client.post(
                    "/api/v1/sessions/focus/batch",
                    json={"focus_records": focus_records}
                )
                
                if response and response.get("status") == "success":
                    return True
                
                logger.warning(f"上传专注度批次失败，重试 {retry + 1}/{self.max_retries}")
            
            except Exception as e:
                logger.error(f"上传专注度批次异常: {e}")
                if retry < self.max_retries - 1:
                    await asyncio.sleep(2 ** retry)  # 指数退避
        
        return False
    
    def get_sync_status(self) -> Dict[str, Any]:
        """
        获取同步状态
        
        Returns:
            同步状态字典
        """
        # 获取未同步数据统计
        unsynced_sessions = len(self.local_db.get_unsynced_sessions())
        unsynced_events = len(self.local_db.get_unsynced_events())
        unsynced_focus = len(self.local_db.get_unsynced_focus_records())
        
        return {
            "is_syncing": self.is_syncing,
            "last_sync_time": self.last_sync_time.isoformat() if self.last_sync_time else None,
            "network_available": self.check_network(),
            "unsynced_data": {
                "sessions": unsynced_sessions,
                "events": unsynced_events,
                "focus_records": unsynced_focus,
                "total": unsynced_sessions + unsynced_events + unsynced_focus
            }
        }
