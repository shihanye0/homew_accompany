"""
异常行为分析器
"""

from typing import Dict, List, Tuple, Any
from datetime import datetime, timedelta
from collections import Counter
import sqlite3


class BehaviorAnalyzer:
    """异常行为分析器"""
    
    def __init__(self, db_path: str):
        """
        初始化分析器
        
        Args:
            db_path: 数据库路径
        """
        self.db_path = db_path
    
    def get_behavior_type_distribution(self, start_date: datetime = None, 
                                      end_date: datetime = None) -> Dict[str, int]:
        """
        获取异常行为类型分布
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            {行为类型: 次数}
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = """
            SELECT event_type, COUNT(*) as count
            FROM behavior_events
            WHERE severity IN ('medium', 'high')
        """
        
        params = []
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        
        query += " GROUP BY event_type ORDER BY count DESC"
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        # 转换为中文标签
        type_labels = {
            'head_down': '低头',
            'laying_down': '趴桌',
            'looking_around': '东张西望',
            'looking_away': '看向别处',
            'touching_face': '摸脸',
            'phone_usage': '使用手机',
            'leaving_seat': '离开座位',
            'no_face': '未检测到人脸',
            'unknown': '未知'
        }
        
        distribution = {}
        for event_type, count in results:
            label = type_labels.get(event_type, event_type)
            distribution[label] = count
        
        return distribution
    
    def get_behavior_time_trend(self, start_date: datetime = None,
                               end_date: datetime = None,
                               interval: str = 'hour') -> List[Tuple[str, int]]:
        """
        获取异常行为时间趋势
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            interval: 时间间隔 ('hour', 'day', 'week')
            
        Returns:
            [(时间标签, 次数), ...]
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 根据间隔选择时间格式
        if interval == 'hour':
            time_format = "%Y-%m-%d %H:00"
        elif interval == 'day':
            time_format = "%Y-%m-%d"
        else:  # week
            time_format = "%Y-W%W"
        
        query = f"""
            SELECT strftime('{time_format}', timestamp) as time_label,
                   COUNT(*) as count
            FROM behavior_events
            WHERE severity IN ('medium', 'high')
        """
        
        params = []
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        
        query += " GROUP BY time_label ORDER BY time_label"
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        return results
    
    def get_top_behaviors(self, limit: int = 5, start_date: datetime = None,
                         end_date: datetime = None) -> List[Dict[str, Any]]:
        """
        获取最常见的异常行为Top N
        
        Args:
            limit: 返回数量
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            [{type, count, percentage, avg_duration}, ...]
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 获取总次数
        total_query = """
            SELECT COUNT(*) as total
            FROM behavior_events
            WHERE severity IN ('medium', 'high')
        """
        
        params = []
        if start_date:
            total_query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        if end_date:
            total_query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        
        cursor.execute(total_query, params)
        total = cursor.fetchone()[0]
        
        if total == 0:
            conn.close()
            return []
        
        # 获取Top N
        query = """
            SELECT event_type,
                   COUNT(*) as count,
                   AVG(duration) as avg_duration
            FROM behavior_events
            WHERE severity IN ('medium', 'high')
        """
        
        params = []
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        
        query += " GROUP BY event_type ORDER BY count DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        # 转换为中文标签
        type_labels = {
            'head_down': '低头',
            'laying_down': '趴桌',
            'looking_around': '东张西望',
            'looking_away': '看向别处',
            'touching_face': '摸脸',
            'phone_usage': '使用手机',
            'leaving_seat': '离开座位',
            'no_face': '未检测到人脸',
            'unknown': '未知'
        }
        
        top_behaviors = []
        for event_type, count, avg_duration in results:
            label = type_labels.get(event_type, event_type)
            percentage = (count / total) * 100
            
            top_behaviors.append({
                'type': label,
                'count': count,
                'percentage': percentage,
                'avg_duration': avg_duration or 0
            })
        
        return top_behaviors
    
    def get_behavior_details(self, start_date: datetime = None,
                            end_date: datetime = None,
                            event_type: str = None,
                            limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取异常行为详细列表
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            event_type: 事件类型过滤
            limit: 返回数量
            
        Returns:
            [{id, type, severity, duration, timestamp, metadata}, ...]
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = """
            SELECT id, event_type, severity, duration, timestamp, metadata
            FROM behavior_events
            WHERE severity IN ('medium', 'high')
        """
        
        params = []
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        if event_type:
            query += " AND event_type = ?"
            params.append(event_type)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        
        # 转换为中文标签
        type_labels = {
            'head_down': '低头',
            'laying_down': '趴桌',
            'looking_around': '东张西望',
            'looking_away': '看向别处',
            'touching_face': '摸脸',
            'phone_usage': '使用手机',
            'leaving_seat': '离开座位',
            'no_face': '未检测到人脸',
            'unknown': '未知'
        }
        
        severity_labels = {
            'low': '低',
            'medium': '中',
            'high': '高'
        }
        
        details = []
        for row in results:
            details.append({
                'id': row['id'],
                'type': type_labels.get(row['event_type'], row['event_type']),
                'type_raw': row['event_type'],
                'severity': severity_labels.get(row['severity'], row['severity']),
                'duration': row['duration'],
                'timestamp': row['timestamp'],
                'metadata': row['metadata']
            })
        
        return details
    
    def get_behavior_statistics(self, start_date: datetime = None,
                               end_date: datetime = None) -> Dict[str, Any]:
        """
        获取异常行为统计摘要
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            {total_count, total_duration, avg_duration, most_common, ...}
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = """
            SELECT COUNT(*) as total_count,
                   SUM(duration) as total_duration,
                   AVG(duration) as avg_duration
            FROM behavior_events
            WHERE severity IN ('medium', 'high')
        """
        
        params = []
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        
        total_count = result[0] or 0
        total_duration = result[1] or 0
        avg_duration = result[2] or 0
        
        # 获取最常见的行为
        cursor.execute("""
            SELECT event_type, COUNT(*) as count
            FROM behavior_events
            WHERE severity IN ('medium', 'high')
            GROUP BY event_type
            ORDER BY count DESC
            LIMIT 1
        """)
        most_common_result = cursor.fetchone()
        
        conn.close()
        
        type_labels = {
            'head_down': '低头',
            'laying_down': '趴桌',
            'looking_around': '东张西望',
            'looking_away': '看向别处',
            'touching_face': '摸脸',
            'phone_usage': '使用手机',
            'leaving_seat': '离开座位',
            'no_face': '未检测到人脸',
            'unknown': '未知'
        }
        
        most_common = None
        most_common_count = 0
        if most_common_result:
            most_common = type_labels.get(most_common_result[0], most_common_result[0])
            most_common_count = most_common_result[1]
        
        return {
            'total_count': total_count,
            'total_duration': total_duration,
            'avg_duration': avg_duration,
            'most_common': most_common,
            'most_common_count': most_common_count
        }
