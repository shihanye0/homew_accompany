"""
数据清理模块
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from pathlib import Path

from data.local_db import DatabaseManager


class DataCleaner:
    """数据清理管理器"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        """
        初始化数据清理器
        
        Args:
            db_manager: 数据库管理器实例
        """
        self.db = db_manager or DatabaseManager()
    
    def clean_synced_data(self, user_id: int, days_to_keep: int = 30) -> Dict[str, int]:
        """
        清理已同步的旧数据
        
        Args:
            user_id: 用户ID
            days_to_keep: 保留最近N天的数据
            
        Returns:
            清理统计字典
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            cursor = self.db.conn.cursor()
            
            # 1. 清理已同步的旧会话
            cursor.execute("""
                DELETE FROM study_sessions
                WHERE user_id = ?
                AND synced = 1
                AND start_time < ?
            """, (user_id, cutoff_date))
            deleted_sessions = cursor.rowcount
            
            # 2. 清理孤立的事件（会话已删除）
            cursor.execute("""
                DELETE FROM behavior_events
                WHERE session_id NOT IN (SELECT id FROM study_sessions)
            """)
            deleted_events = cursor.rowcount
            
            # 3. 清理孤立的专注度记录
            cursor.execute("""
                DELETE FROM focus_records
                WHERE session_id NOT IN (SELECT id FROM study_sessions)
            """)
            deleted_focus = cursor.rowcount
            
            self.db.conn.commit()
            
            result = {
                'deleted_sessions': deleted_sessions,
                'deleted_events': deleted_events,
                'deleted_focus': deleted_focus
            }
            
            print(f"✓ 清理已同步数据完成:")
            print(f"  - 删除会话: {deleted_sessions} 条")
            print(f"  - 删除事件: {deleted_events} 条")
            print(f"  - 删除专注度记录: {deleted_focus} 条")
            
            return result
            
        except Exception as e:
            print(f"✗ 清理已同步数据失败: {e}")
            self.db.conn.rollback()
            return {
                'deleted_sessions': 0,
                'deleted_events': 0,
                'deleted_focus': 0
            }
    
    def clean_old_data(self, user_id: int, days_to_keep: int = 90) -> Dict[str, int]:
        """
        清理所有旧数据（包括未同步的）
        
        Args:
            user_id: 用户ID
            days_to_keep: 保留最近N天的数据
            
        Returns:
            清理统计字典
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            cursor = self.db.conn.cursor()
            
            # 1. 获取要删除的会话ID
            cursor.execute("""
                SELECT id FROM study_sessions
                WHERE user_id = ?
                AND start_time < ?
            """, (user_id, cutoff_date))
            session_ids = [row['id'] for row in cursor.fetchall()]
            
            if not session_ids:
                print("没有需要清理的数据")
                return {
                    'deleted_sessions': 0,
                    'deleted_events': 0,
                    'deleted_focus': 0
                }
            
            # 2. 删除相关事件
            placeholders = ','.join('?' * len(session_ids))
            cursor.execute(f"""
                DELETE FROM behavior_events
                WHERE session_id IN ({placeholders})
            """, session_ids)
            deleted_events = cursor.rowcount
            
            # 3. 删除相关专注度记录
            cursor.execute(f"""
                DELETE FROM focus_records
                WHERE session_id IN ({placeholders})
            """, session_ids)
            deleted_focus = cursor.rowcount
            
            # 4. 删除会话
            cursor.execute(f"""
                DELETE FROM study_sessions
                WHERE id IN ({placeholders})
            """, session_ids)
            deleted_sessions = cursor.rowcount
            
            self.db.conn.commit()
            
            result = {
                'deleted_sessions': deleted_sessions,
                'deleted_events': deleted_events,
                'deleted_focus': deleted_focus
            }
            
            print(f"✓ 清理旧数据完成:")
            print(f"  - 删除会话: {deleted_sessions} 条")
            print(f"  - 删除事件: {deleted_events} 条")
            print(f"  - 删除专注度记录: {deleted_focus} 条")
            
            return result
            
        except Exception as e:
            print(f"✗ 清理旧数据失败: {e}")
            self.db.conn.rollback()
            return {
                'deleted_sessions': 0,
                'deleted_events': 0,
                'deleted_focus': 0
            }
    
    def clean_incomplete_sessions(self, user_id: int) -> int:
        """
        清理未完成的会话
        
        Args:
            user_id: 用户ID
            
        Returns:
            清理数量
        """
        try:
            cursor = self.db.conn.cursor()
            
            # 删除状态为active或interrupted的会话
            cursor.execute("""
                DELETE FROM study_sessions
                WHERE user_id = ?
                AND status IN ('active', 'interrupted')
            """, (user_id,))
            
            deleted_count = cursor.rowcount
            self.db.conn.commit()
            
            print(f"✓ 清理未完成会话: {deleted_count} 条")
            return deleted_count
            
        except Exception as e:
            print(f"✗ 清理未完成会话失败: {e}")
            self.db.conn.rollback()
            return 0
    
    def vacuum_database(self) -> bool:
        """
        优化数据库（VACUUM）
        
        Returns:
            是否成功
        """
        try:
            # 获取优化前的大小
            db_path = Path(self.db.db_path)
            size_before = db_path.stat().st_size
            
            # 执行VACUUM
            cursor = self.db.conn.cursor()
            cursor.execute("VACUUM")
            self.db.conn.commit()
            
            # 获取优化后的大小
            size_after = db_path.stat().st_size
            saved = size_before - size_after
            
            print(f"✓ 数据库优化完成:")
            print(f"  - 优化前: {size_before / 1024:.2f} KB")
            print(f"  - 优化后: {size_after / 1024:.2f} KB")
            print(f"  - 节省空间: {saved / 1024:.2f} KB")
            
            return True
            
        except Exception as e:
            print(f"✗ 数据库优化失败: {e}")
            return False
    
    def get_storage_info(self, user_id: int) -> Dict[str, Any]:
        """
        获取存储信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            存储信息字典
        """
        try:
            cursor = self.db.conn.cursor()
            
            # 统计会话数
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN synced = 1 THEN 1 ELSE 0 END) as synced,
                    SUM(CASE WHEN synced = 0 THEN 1 ELSE 0 END) as unsynced
                FROM study_sessions
                WHERE user_id = ?
            """, (user_id,))
            session_stats = dict(cursor.fetchone())
            
            # 统计事件数
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM behavior_events be
                JOIN study_sessions ss ON be.session_id = ss.id
                WHERE ss.user_id = ?
            """, (user_id,))
            event_count = cursor.fetchone()['count']
            
            # 统计专注度记录数
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM focus_records fr
                JOIN study_sessions ss ON fr.session_id = ss.id
                WHERE ss.user_id = ?
            """, (user_id,))
            focus_count = cursor.fetchone()['count']
            
            # 数据库文件大小
            db_path = Path(self.db.db_path)
            db_size = db_path.stat().st_size if db_path.exists() else 0
            
            # 计算最早和最新数据日期
            cursor.execute("""
                SELECT 
                    MIN(start_time) as earliest,
                    MAX(start_time) as latest
                FROM study_sessions
                WHERE user_id = ?
            """, (user_id,))
            date_range = dict(cursor.fetchone())
            
            return {
                'sessions': session_stats,
                'event_count': event_count,
                'focus_count': focus_count,
                'db_size': db_size,
                'db_size_mb': db_size / (1024 * 1024),
                'earliest_date': date_range['earliest'],
                'latest_date': date_range['latest']
            }
            
        except Exception as e:
            print(f"✗ 获取存储信息失败: {e}")
            return {
                'sessions': {'total': 0, 'synced': 0, 'unsynced': 0},
                'event_count': 0,
                'focus_count': 0,
                'db_size': 0,
                'db_size_mb': 0,
                'earliest_date': None,
                'latest_date': None
            }
    
    def clean_all_user_data(self, user_id: int) -> bool:
        """
        清理用户所有数据（危险操作）
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否成功
        """
        try:
            cursor = self.db.conn.cursor()
            
            # 1. 删除专注度记录
            cursor.execute("""
                DELETE FROM focus_records
                WHERE session_id IN (
                    SELECT id FROM study_sessions WHERE user_id = ?
                )
            """, (user_id,))
            
            # 2. 删除行为事件
            cursor.execute("""
                DELETE FROM behavior_events
                WHERE session_id IN (
                    SELECT id FROM study_sessions WHERE user_id = ?
                )
            """, (user_id,))
            
            # 3. 删除学习会话
            cursor.execute("""
                DELETE FROM study_sessions
                WHERE user_id = ?
            """, (user_id,))
            
            # 4. 删除用户设置
            cursor.execute("""
                DELETE FROM user_settings
                WHERE user_id = ?
            """, (user_id,))
            
            self.db.conn.commit()
            
            print(f"✓ 清理用户所有数据完成: user_id={user_id}")
            return True
            
        except Exception as e:
            print(f"✗ 清理用户数据失败: {e}")
            self.db.conn.rollback()
            return False

