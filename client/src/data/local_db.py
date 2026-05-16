"""
本地SQLite数据库管理
"""

import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from utils.paths import get_database_file


class DatabaseManager:
    """本地数据库管理器"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        初始化数据库管理器
        
        Args:
            db_path: 数据库文件路径，默认使用项目data目录
        """
        if db_path is None:
            db_path = str(get_database_file())
        
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        
        # 初始化数据库
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        
        cursor = self.conn.cursor()
        
        # 创建学习会话表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                local_session_id TEXT UNIQUE NOT NULL,
                server_session_id INTEGER,
                user_id INTEGER NOT NULL,
                start_time DATETIME NOT NULL,
                end_time DATETIME,
                duration INTEGER,
                focus_score REAL,
                status TEXT NOT NULL,
                synced BOOLEAN DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建行为事件表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS behavior_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                duration INTEGER,
                timestamp DATETIME NOT NULL,
                metadata TEXT,
                synced BOOLEAN DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES study_sessions(id)
            )
        """)
        
        # 创建专注度记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS focus_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                focus_score REAL NOT NULL,
                timestamp DATETIME NOT NULL,
                synced BOOLEAN DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES study_sessions(id)
            )
        """)
        
        # 创建用户设置表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                settings_json TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建备份记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS backup_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                backup_type TEXT NOT NULL,
                backup_path TEXT NOT NULL,
                file_size INTEGER,
                backup_date DATETIME NOT NULL,
                status TEXT DEFAULT 'success',
                error_message TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建消息表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER,
                from_user_id INTEGER NOT NULL,
                from_nickname TEXT,
                content TEXT NOT NULL,
                message_type VARCHAR(50),
                received_at TIMESTAMP NOT NULL,
                is_read BOOLEAN DEFAULT 0,
                is_synced BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 创建成就表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                achievement_id TEXT NOT NULL,
                unlocked_at DATETIME NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, achievement_id)
            )
        """)
        
        # 创建建议历史表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS suggestion_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                suggestion_id TEXT NOT NULL,
                adopted_at DATETIME NOT NULL,
                status TEXT DEFAULT 'adopted',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, suggestion_id)
            )
        """)
        
        # 创建索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_synced 
            ON study_sessions(synced)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_synced 
            ON behavior_events(synced)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_focus_synced 
            ON focus_records(synced)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_settings_user_id 
            ON user_settings(user_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_backup_records_user_id 
            ON backup_records(user_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_message_id 
            ON messages(message_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_received_at 
            ON messages(received_at)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_achievements_user_id 
            ON achievements(user_id)
        """)
        
        self.conn.commit()
    
    def create_session(self, local_session_id: str, user_id: int, 
                      start_time: datetime) -> int:
        """
        创建学习会话
        
        Args:
            local_session_id: 本地会话ID（UUID）
            user_id: 用户ID
            start_time: 开始时间
            
        Returns:
            会话ID
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO study_sessions 
            (local_session_id, user_id, start_time, status)
            VALUES (?, ?, ?, 'active')
        """, (local_session_id, user_id, start_time))
        self.conn.commit()
        return cursor.lastrowid
    
    def update_session(self, session_id: int, end_time: datetime, 
                      duration: int, focus_score: float, status: str = 'completed'):
        """
        更新学习会话
        
        Args:
            session_id: 会话ID
            end_time: 结束时间
            duration: 持续时长（秒）
            focus_score: 专注度得分
            status: 状态
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE study_sessions
            SET end_time = ?, duration = ?, focus_score = ?, status = ?
            WHERE id = ?
        """, (end_time, duration, focus_score, status, session_id))
        self.conn.commit()
    
    def add_event(self, session_id: int, event_type: str, severity: str,
                 duration: int, timestamp: datetime, metadata: Optional[Dict] = None):
        """
        添加行为事件
        
        Args:
            session_id: 会话ID
            event_type: 事件类型
            severity: 严重程度
            duration: 持续时长
            timestamp: 时间戳
            metadata: 元数据
        """
        cursor = self.conn.cursor()
        metadata_json = json.dumps(metadata) if metadata else None
        cursor.execute("""
            INSERT INTO behavior_events
            (session_id, event_type, severity, duration, timestamp, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (session_id, event_type, severity, duration, timestamp, metadata_json))
        self.conn.commit()
    
    def add_focus_record(self, session_id: int, focus_score: float, 
                        timestamp: datetime):
        """
        添加专注度记录
        
        Args:
            session_id: 会话ID
            focus_score: 专注度得分
            timestamp: 时间戳
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO focus_records
            (session_id, focus_score, timestamp)
            VALUES (?, ?, ?)
        """, (session_id, focus_score, timestamp))
        self.conn.commit()
    
    def get_unsynced_sessions(self) -> List[Dict[str, Any]]:
        """
        获取未同步的会话
        
        Returns:
            未同步会话列表
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM study_sessions
            WHERE synced = 0 AND status = 'completed'
        """)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_unsynced_events(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        获取未同步的事件
        
        Args:
            limit: 限制数量
            
        Returns:
            未同步事件列表
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM behavior_events
            WHERE synced = 0
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_unsynced_focus_records(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        获取未同步的专注度记录
        
        Args:
            limit: 限制数量
            
        Returns:
            未同步专注度记录列表
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM focus_records
            WHERE synced = 0
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def mark_session_synced(self, session_id: int, server_session_id: Optional[int] = None):
        """
        标记会话已同步
        
        Args:
            session_id: 本地会话ID
            server_session_id: 服务器会话ID（可选）
        """
        cursor = self.conn.cursor()
        if server_session_id:
            cursor.execute("""
                UPDATE study_sessions
                SET synced = 1, server_session_id = ?
                WHERE id = ?
            """, (server_session_id, session_id))
        else:
            cursor.execute("""
                UPDATE study_sessions
                SET synced = 1
                WHERE id = ?
            """, (session_id,))
        self.conn.commit()
    
    def mark_event_synced(self, event_id: int):
        """
        标记单个事件已同步
        
        Args:
            event_id: 事件ID
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE behavior_events
            SET synced = 1
            WHERE id = ?
        """, (event_id,))
        self.conn.commit()
    
    def mark_events_synced(self, event_ids: List[int]):
        """
        标记多个事件已同步
        
        Args:
            event_ids: 事件ID列表
        """
        if not event_ids:
            return
        cursor = self.conn.cursor()
        placeholders = ','.join('?' * len(event_ids))
        cursor.execute(f"""
            UPDATE behavior_events
            SET synced = 1
            WHERE id IN ({placeholders})
        """, event_ids)
        self.conn.commit()
    
    def mark_focus_record_synced(self, record_id: int):
        """
        标记专注度记录已同步
        
        Args:
            record_id: 记录ID
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE focus_records
            SET synced = 1
            WHERE id = ?
        """, (record_id,))
        self.conn.commit()
    
    def get_today_stats(self, user_id: int) -> Dict[str, Any]:
        """
        获取今日统计

        Args:
            user_id: 用户ID

        Returns:
            统计数据
        """
        cursor = self.conn.cursor()

        # 获取今天的日期范围（本地时间）
        from datetime import datetime, timedelta
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)

        # 转换为字符串格式（SQLite兼容）
        today_start_str = today_start.strftime('%Y-%m-%d %H:%M:%S')
        today_end_str = today_end.strftime('%Y-%m-%d %H:%M:%S')

        # 今日学习时长（包含interrupted会话）
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("""
            SELECT COALESCE(SUM(
                CASE
                    WHEN status = 'completed' THEN duration
                    WHEN status = 'active' THEN
                        CAST((julianday(?) - julianday(start_time)) * 86400 AS INTEGER)
                    WHEN status = 'interrupted' THEN
                        CAST((julianday(COALESCE(end_time, ?)) - julianday(start_time)) * 86400 AS INTEGER)
                    ELSE 0
                END
            ), 0) as total_duration
            FROM study_sessions
            WHERE user_id = ?
            AND start_time >= ?
            AND start_time < ?
            AND status IN ('completed', 'active', 'interrupted')
        """, (now_str, now_str, user_id, today_start_str, today_end_str))
        total_duration = cursor.fetchone()['total_duration']

        # 今日平均专注度（包含interrupted）
        cursor.execute("""
            SELECT COALESCE(AVG(focus_score), 0) as avg_focus
            FROM study_sessions
            WHERE user_id = ?
            AND start_time >= ?
            AND start_time < ?
            AND status IN ('completed', 'active', 'interrupted')
            AND focus_score > 0
        """, (user_id, today_start_str, today_end_str))
        avg_focus = cursor.fetchone()['avg_focus']

        # 今日异常次数
        cursor.execute("""
            SELECT COUNT(*) as alert_count
            FROM behavior_events be
            JOIN study_sessions ss ON be.session_id = ss.id
            WHERE ss.user_id = ?
            AND ss.start_time >= ?
            AND ss.start_time < ?
            AND be.severity IN ('medium', 'high')
        """, (user_id, today_start_str, today_end_str))
        alert_count = cursor.fetchone()['alert_count']

        return {
            'total_duration': total_duration,
            'avg_focus': avg_focus,
            'alert_count': alert_count
        }
    
    def get_user_settings(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        获取用户设置
        
        Args:
            user_id: 用户ID
            
        Returns:
            设置字典，如果不存在返回None
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT settings_json FROM user_settings
            WHERE user_id = ?
        """, (user_id,))
        
        row = cursor.fetchone()
        if row:
            return json.loads(row['settings_json'])
        return None
    
    def save_user_settings(self, user_id: int, settings: Dict[str, Any]) -> bool:
        """
        保存用户设置
        
        Args:
            user_id: 用户ID
            settings: 设置字典
            
        Returns:
            是否成功
        """
        try:
            cursor = self.conn.cursor()
            settings_json = json.dumps(settings, ensure_ascii=False)
            
            # 使用REPLACE实现插入或更新
            cursor.execute("""
                INSERT OR REPLACE INTO user_settings 
                (user_id, settings_json, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (user_id, settings_json))
            
            self.conn.commit()
            return True
        except Exception as e:
            print(f"保存用户设置失败: {e}")
            return False
    
    def save_message(self, message_data: dict) -> int:
        """
        保存接收到的消息到本地数据库
        
        Args:
            message_data: {
                'message_id': int,
                'from_user_id': int,
                'from_nickname': str,  # 可选
                'content': str,
                'message_type': str,
                'timestamp': str (ISO format)
            }
        
        Returns:
            int: 本地数据库中的消息ID，如果消息已存在返回-1
        """
        cursor = self.conn.cursor()
        
        # 检查消息是否已存在
        cursor.execute("""
            SELECT id FROM messages WHERE message_id = ?
        """, (message_data.get('message_id'),))
        
        if cursor.fetchone():
            print(f"消息 {message_data.get('message_id')} 已存在，跳过保存")
            return -1
        
        # 插入消息（包含from_nickname字段）
        cursor.execute("""
            INSERT INTO messages
            (message_id, from_user_id, from_nickname, content, message_type, received_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            message_data.get('message_id'),
            message_data.get('from_user_id'),
            message_data.get('from_nickname', '家长'),  # 默认值改为'家长'
            message_data.get('content', ''),
            message_data.get('message_type', 'parent_reminder'),
            message_data.get('timestamp', datetime.now().isoformat())
        ))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_recent_messages(self, limit: int = 50) -> List[dict]:
        """
        获取最近的消息记录
        
        Args:
            limit: 返回的最大消息数量
        
        Returns:
            List[dict]: 消息列表，按received_at降序
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM messages
            ORDER BY received_at DESC
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def mark_message_read(self, message_id: int):
        """
        标记消息为已读
        
        Args:
            message_id: 消息ID
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE messages
            SET is_read = 1
            WHERE message_id = ?
        """, (message_id,))
        self.conn.commit()
    
    def get_unread_message_count(self) -> int:
        """
        获取未读消息数量
        
        Returns:
            未读消息数量
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) as count FROM messages
            WHERE is_read = 0
        """)
        return cursor.fetchone()['count']
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None


# 别名，保持兼容性
LocalDatabase = DatabaseManager
