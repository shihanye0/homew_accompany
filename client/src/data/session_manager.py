"""
学习会话管理器
"""

import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
import asyncio

from data.local_db import DatabaseManager


class SessionManager:
    """学习会话管理器 - 双写模式（SQLite + API）"""

    def __init__(self, user_id: int, db_manager: Optional[DatabaseManager] = None, api_client=None):
        """
        初始化会话管理器

        Args:
            user_id: 用户ID
            db_manager: 数据库管理器实例
            api_client: API客户端实例（新增）
        """
        self.user_id = user_id
        self.db = db_manager or DatabaseManager()
        self.api_client = api_client  # 新增：API客户端

        # 清理未完成的会话
        self._cleanup_incomplete_sessions()

        # 当前会话
        self.current_session_id: Optional[int] = None  # SQLite会话ID
        self.current_local_session_id: Optional[str] = None  # UUID
        self.server_session_id: Optional[int] = None  # 新增：服务器会话ID
        self.session_start_time: Optional[datetime] = None

        # 事件缓存（用于批量插入）
        self.event_buffer: List[Dict[str, Any]] = []
        self.buffer_size = 3  # 减少到3条，加快异常次数更新
    
    def start_session(self) -> str:
        """
        开始新的学习会话（双写模式：SQLite + API）

        Returns:
            本地会话ID（UUID）
        """
        # 生成UUID
        self.current_local_session_id = str(uuid.uuid4())
        self.session_start_time = datetime.now()

        # 1. 写入SQLite（保留）
        self.current_session_id = self.db.create_session(
            local_session_id=self.current_local_session_id,
            user_id=self.user_id,
            start_time=self.session_start_time
        )
        print(f"✓ SQLite会话创建成功: {self.current_session_id}")

        # 2. 调用API（新增）
        if self.api_client:
            try:
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                response = loop.run_until_complete(
                    self.api_client.post("/api/v1/sessions/start", json={})
                )
                loop.close()

                if response and response.get("id"):
                    self.server_session_id = response["id"]
                    print(f"✓ 服务器会话创建成功: {self.server_session_id}")
                else:
                    print(f"⚠ 服务器会话创建失败，使用本地模式")
            except Exception as e:
                print(f"⚠ API调用失败: {e}，使用本地模式")

        return self.current_local_session_id
    
    def end_session(self, focus_score: float) -> Dict[str, Any]:
        """
        结束当前学习会话（双写模式：SQLite + API）

        Args:
            focus_score: 最终专注度得分

        Returns:
            会话统计信息
        """
        if not self.current_session_id:
            raise ValueError("没有活动的学习会话")

        # 刷新事件缓冲区
        self._flush_event_buffer()

        # 计算持续时长
        end_time = datetime.now()
        duration = int((end_time - self.session_start_time).total_seconds())

        # 1. 更新SQLite（保留）
        self.db.update_session(
            session_id=self.current_session_id,
            end_time=end_time,
            duration=duration,
            focus_score=focus_score,
            status='completed'
        )
        print(f"✓ SQLite会话结束成功")

        # 2. 调用API（新增）
        if self.api_client and self.server_session_id:
            try:
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                response = loop.run_until_complete(
                    self.api_client.post("/api/v1/sessions/end", json={
                        "focus_score": focus_score
                    })
                )
                loop.close()

                if response and response.get("id"):
                    print(f"✓ 服务器会话结束成功")
                else:
                    print(f"⚠ 服务器会话结束失败")
            except Exception as e:
                print(f"⚠ API调用失败: {e}")

        # 返回统计信息
        stats = {
            'session_id': self.current_session_id,
            'local_session_id': self.current_local_session_id,
            'server_session_id': self.server_session_id,
            'duration': duration,
            'focus_score': focus_score,
            'start_time': self.session_start_time,
            'end_time': end_time
        }

        # 重置当前会话
        self.current_session_id = None
        self.current_local_session_id = None
        self.server_session_id = None
        self.session_start_time = None

        return stats
    
    def record_event(self, event_type: str, severity: str = 'low',
                    duration: int = 0, metadata: Optional[Dict] = None):
        """
        记录行为事件
        
        Args:
            event_type: 事件类型（head_down, laying, look_around, leave_seat等）
            severity: 严重程度（low, medium, high）
            duration: 持续时长（秒）
            metadata: 额外元数据
        """
        if not self.current_session_id:
            return
        
        event = {
            'session_id': self.current_session_id,
            'event_type': event_type,
            'severity': severity,
            'duration': duration,
            'timestamp': datetime.now(),
            'metadata': metadata
        }
        
        # 添加到缓冲区
        self.event_buffer.append(event)
        
        # 如果缓冲区满了，刷新到数据库
        if len(self.event_buffer) >= self.buffer_size:
            self._flush_event_buffer()
    
    def record_focus(self, focus_score: float):
        """
        记录专注度
        
        Args:
            focus_score: 专注度得分
        """
        if not self.current_session_id:
            return
        
        self.db.add_focus_record(
            session_id=self.current_session_id,
            focus_score=focus_score,
            timestamp=datetime.now()
        )
    
    def _flush_event_buffer(self):
        """刷新事件缓冲区到数据库"""
        if not self.event_buffer:
            return
        
        for event in self.event_buffer:
            self.db.add_event(**event)
        
        self.event_buffer.clear()
    
    def get_unsynced_data(self) -> Dict[str, Any]:
        """
        获取未同步的数据
        
        Returns:
            未同步数据字典
        """
        return {
            'sessions': self.db.get_unsynced_sessions(),
            'events': self.db.get_unsynced_events()
        }
    
    def mark_synced(self, session_id: int, server_session_id: int,
                   event_ids: Optional[List[int]] = None):
        """
        标记数据已同步
        
        Args:
            session_id: 本地会话ID
            server_session_id: 服务器会话ID
            event_ids: 已同步的事件ID列表
        """
        self.db.mark_session_synced(session_id, server_session_id)
        
        if event_ids:
            self.db.mark_events_synced(event_ids)
    
    def get_today_stats(self) -> Dict[str, Any]:
        """
        获取今日统计（API优先，SQLite备用）

        Returns:
            今日统计数据
        """
        # 1. 尝试从API获取（优先）
        if self.api_client:
            try:
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                response = loop.run_until_complete(
                    self.api_client.get("/api/v1/statistics/today")
                )
                loop.close()

                if response and isinstance(response, dict):
                    print(f"✓ 从服务器获取统计数据")

                    # 修复：解析嵌套的data字段，并映射字段名
                    if 'data' in response:
                        data = response['data']
                        return {
                            'total_duration': data.get('total_duration', 0),
                            'avg_focus': data.get('avg_focus_score', 0),  # 字段名映射
                            'alert_count': data.get('posture_alerts', 0)
                        }
                    else:
                        # 向后兼容：如果没有data字段，尝试直接解析
                        return {
                            'total_duration': response.get('total_duration', 0),
                            'avg_focus': response.get('avg_focus', response.get('avg_focus_score', 0)),
                            'alert_count': response.get('alert_count', response.get('posture_alerts', 0))
                        }
            except Exception as e:
                print(f"⚠ API获取统计失败: {e}，使用本地数据")

        # 2. 回退到SQLite
        return self.db.get_today_stats(self.user_id)
    
    def get_current_session(self) -> Optional[Dict[str, Any]]:
        """
        获取当前会话信息

        Returns:
            当前会话信息字典，如果没有活动会话则返回None
        """
        if not self.current_session_id:
            return None

        return {
            'id': self.current_session_id,
            'local_session_id': self.current_local_session_id,
            'server_session_id': self.server_session_id,
            'start_time': self.session_start_time,
            'user_id': self.user_id
        }

    def close(self):
        """关闭会话管理器"""
        # 刷新缓冲区
        self._flush_event_buffer()

        # 关闭数据库连接
        self.db.close()
    
    def _cleanup_incomplete_sessions(self):
        """清理未完成的会话"""
        try:
            cursor = self.db.conn.cursor()

            # 修复：只清理超过1小时的异常会话，保留最近的active会话
            from datetime import datetime, timedelta
            one_hour_ago = (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')

            cursor.execute("""
                UPDATE study_sessions
                SET status = 'interrupted', end_time = start_time
                WHERE user_id = ?
                AND status = 'active'
                AND start_time < ?
            """, (self.user_id, one_hour_ago))
            self.db.conn.commit()

            affected = cursor.rowcount
            if affected > 0:
                print(f"✓ 清理了 {affected} 个超过1小时的未完成会话")
        except Exception as e:
            print(f"✗ 清理未完成会话失败: {e}")
