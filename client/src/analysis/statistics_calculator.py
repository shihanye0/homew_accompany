"""
统计计算器模块
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import sqlite3

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.paths import get_database_file
from utils.data_cache import StatisticsCache


class StatisticsCalculator:
    """统计计算器类"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        初始化统计计算器
        
        Args:
            db_path: 数据库路径，默认使用项目数据目录
        """
        if db_path is None:
            db_path = str(get_database_file())
        
        self.db_path = db_path
        
        # 初始化缓存系统
        self.cache = StatisticsCache()
    
    def calculate_daily_stats(self, user_id: int, date: str) -> Dict[str, Any]:
        """
        计算每日统计
        
        Args:
            user_id: 用户ID
            date: 日期字符串 (YYYY-MM-DD)
            
        Returns:
            每日统计数据字典
        """
        # 尝试从缓存获取
        cache_key = f"daily_stats_{user_id}_{date}"
        cached_result = self.cache.get_short_term(cache_key)
        if cached_result is not None:
            return cached_result
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # 查询当天的所有会话
            cursor.execute("""
                SELECT 
                    COUNT(*) as session_count,
                    COALESCE(SUM(duration), 0) as total_duration,
                    COALESCE(AVG(focus_score), 0) as avg_focus_score,
                    COALESCE(MAX(focus_score), 0) as max_focus_score,
                    COALESCE(MIN(focus_score), 0) as min_focus_score
                FROM study_sessions
                WHERE user_id = ? 
                AND DATE(start_time) = ?
                AND status = 'completed'
            """, (user_id, date))
            
            session_stats = dict(cursor.fetchone())
            
            # 查询当天的行为事件统计
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_alerts,
                    SUM(CASE WHEN event_type = 'head_down' THEN 1 ELSE 0 END) as head_down_count,
                    SUM(CASE WHEN event_type = 'laying' THEN 1 ELSE 0 END) as laying_count,
                    SUM(CASE WHEN event_type = 'look_around' THEN 1 ELSE 0 END) as look_around_count,
                    SUM(CASE WHEN event_type = 'leave_seat' THEN 1 ELSE 0 END) as leave_seat_count
                FROM behavior_events be
                JOIN study_sessions ss ON be.session_id = ss.id
                WHERE ss.user_id = ?
                AND DATE(be.timestamp) = ?
            """, (user_id, date))
            
            event_stats = dict(cursor.fetchone())
            
            # 计算专注时长（专注度>70%的时长）
            cursor.execute("""
                SELECT COALESCE(SUM(duration), 0) as focus_duration
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) = ?
                AND status = 'completed'
                AND focus_score > 70
            """, (user_id, date))
            
            focus_duration = cursor.fetchone()['focus_duration']
            
            # 组装统计数据
            stats = {
                'user_id': user_id,
                'date': date,
                'session_count': session_stats['session_count'],
                'total_duration': session_stats['total_duration'],
                'focus_duration': focus_duration,
                'avg_focus_score': round(session_stats['avg_focus_score'], 2),
                'max_focus_score': round(session_stats['max_focus_score'], 2),
                'min_focus_score': round(session_stats['min_focus_score'], 2),
                'posture_alerts': event_stats['total_alerts'],
                'head_down_count': event_stats['head_down_count'],
                'laying_count': event_stats['laying_count'],
                'look_around_count': event_stats['look_around_count'],
                'leave_seat_count': event_stats['leave_seat_count']
            }
            
            # 计算学习效率得分
            stats['efficiency_score'] = self.calculate_efficiency_score(stats)
            
            # 计算健康得分
            stats['health_score'] = self.calculate_health_score(stats)
            
            # 缓存结果（30秒）
            self.cache.set_short_term(cache_key, stats)
            
            return stats
            
        finally:
            conn.close()
    
    def calculate_weekly_stats(self, user_id: int, year: int, week: int) -> Dict[str, Any]:
        """
        计算每周统计
        
        Args:
            user_id: 用户ID
            year: 年份
            week: 周数 (1-53)
            
        Returns:
            每周统计数据字典
        """
        # 尝试从缓存获取
        cache_key = f"weekly_stats_{user_id}_{year}_{week}"
        cached_result = self.cache.get_long_term(cache_key)
        if cached_result is not None:
            return cached_result
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # 计算该周的起止日期
            # ISO周从周一开始
            first_day = datetime.strptime(f'{year}-W{week:02d}-1', '%Y-W%W-%w')
            last_day = first_day + timedelta(days=6)
            
            # 查询该周的所有会话
            cursor.execute("""
                SELECT 
                    COUNT(*) as session_count,
                    COALESCE(SUM(duration), 0) as total_duration,
                    COALESCE(AVG(focus_score), 0) as avg_focus_score,
                    COUNT(DISTINCT DATE(start_time)) as study_days
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
                AND status = 'completed'
            """, (user_id, first_day.strftime('%Y-%m-%d'), last_day.strftime('%Y-%m-%d')))
            
            session_stats = dict(cursor.fetchone())
            
            # 查询该周的行为事件统计
            cursor.execute("""
                SELECT COUNT(*) as total_alerts
                FROM behavior_events be
                JOIN study_sessions ss ON be.session_id = ss.id
                WHERE ss.user_id = ?
                AND DATE(be.timestamp) BETWEEN ? AND ?
            """, (user_id, first_day.strftime('%Y-%m-%d'), last_day.strftime('%Y-%m-%d')))
            
            total_alerts = cursor.fetchone()['total_alerts']
            
            # 组装统计数据
            stats = {
                'user_id': user_id,
                'year': year,
                'week': week,
                'start_date': first_day.strftime('%Y-%m-%d'),
                'end_date': last_day.strftime('%Y-%m-%d'),
                'session_count': session_stats['session_count'],
                'total_duration': session_stats['total_duration'],
                'avg_focus_score': round(session_stats['avg_focus_score'], 2),
                'total_posture_alerts': total_alerts,
                'study_days': session_stats['study_days']
            }
            
            # 计算学习效率得分
            stats['efficiency_score'] = self.calculate_efficiency_score(stats)
            
            # 计算健康得分
            stats['health_score'] = self.calculate_health_score(stats)
            
            # 缓存结果（60秒）
            self.cache.set_long_term(cache_key, stats)
            
            return stats
            
        finally:
            conn.close()
    
    def calculate_monthly_stats(self, user_id: int, year: int, month: int) -> Dict[str, Any]:
        """
        计算每月统计
        
        Args:
            user_id: 用户ID
            year: 年份
            month: 月份 (1-12)
            
        Returns:
            每月统计数据字典
        """
        # 尝试从缓存获取
        cache_key = f"monthly_stats_{user_id}_{year}_{month}"
        cached_result = self.cache.get_long_term(cache_key)
        if cached_result is not None:
            return cached_result
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # 计算该月的起止日期
            first_day = datetime(year, month, 1)
            if month == 12:
                last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
            else:
                last_day = datetime(year, month + 1, 1) - timedelta(days=1)
            
            # 查询该月的所有会话
            cursor.execute("""
                SELECT 
                    COUNT(*) as session_count,
                    COALESCE(SUM(duration), 0) as total_duration,
                    COALESCE(AVG(focus_score), 0) as avg_focus_score,
                    COUNT(DISTINCT DATE(start_time)) as study_days
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
                AND status = 'completed'
            """, (user_id, first_day.strftime('%Y-%m-%d'), last_day.strftime('%Y-%m-%d')))
            
            session_stats = dict(cursor.fetchone())
            
            # 查询该月的行为事件统计
            cursor.execute("""
                SELECT COUNT(*) as total_alerts
                FROM behavior_events be
                JOIN study_sessions ss ON be.session_id = ss.id
                WHERE ss.user_id = ?
                AND DATE(be.timestamp) BETWEEN ? AND ?
            """, (user_id, first_day.strftime('%Y-%m-%d'), last_day.strftime('%Y-%m-%d')))
            
            total_alerts = cursor.fetchone()['total_alerts']
            
            # 组装统计数据
            stats = {
                'user_id': user_id,
                'year': year,
                'month': month,
                'start_date': first_day.strftime('%Y-%m-%d'),
                'end_date': last_day.strftime('%Y-%m-%d'),
                'session_count': session_stats['session_count'],
                'total_duration': session_stats['total_duration'],
                'avg_focus_score': round(session_stats['avg_focus_score'], 2),
                'total_posture_alerts': total_alerts,
                'study_days': session_stats['study_days']
            }
            
            # 计算学习效率得分
            stats['efficiency_score'] = self.calculate_efficiency_score(stats)
            
            # 计算健康得分
            stats['health_score'] = self.calculate_health_score(stats)
            
            # 缓存结果（60秒）
            self.cache.set_long_term(cache_key, stats)
            
            return stats
            
        finally:
            conn.close()
    
    def calculate_efficiency_score(self, data: Dict[str, Any]) -> float:
        """
        计算学习效率得分 (0-100)
        
        评分标准：
        - 专注度权重 40%
        - 学习时长权重 30%
        - 姿态质量权重 20%
        - 持续性权重 10%
        
        Args:
            data: 统计数据字典
            
        Returns:
            效率得分 (0-100)
        """
        # 专注度得分 (40%)
        avg_focus = data.get('avg_focus_score', 0)
        focus_score = avg_focus * 0.4
        
        # 学习时长得分 (30%)
        # 理想学习时长：每天2-4小时，每周14-28小时，每月60-120小时
        total_duration = data.get('total_duration', 0) / 3600  # 转换为小时
        
        if 'date' in data:  # 每日统计
            ideal_min, ideal_max = 2, 4
        elif 'week' in data:  # 每周统计
            ideal_min, ideal_max = 14, 28
        elif 'month' in data:  # 每月统计
            ideal_min, ideal_max = 60, 120
        else:
            ideal_min, ideal_max = 2, 4
        
        if total_duration < ideal_min:
            duration_score = (total_duration / ideal_min) * 100 * 0.3
        elif total_duration <= ideal_max:
            duration_score = 100 * 0.3
        else:
            # 超过理想时长，得分递减
            duration_score = max(0, 100 - (total_duration - ideal_max) * 5) * 0.3
        
        # 姿态质量得分 (20%)
        # 基于姿态提醒次数，每小时提醒次数越少越好
        if total_duration > 0:
            alerts_per_hour = data.get('posture_alerts', 0) / total_duration if 'posture_alerts' in data else \
                             data.get('total_posture_alerts', 0) / total_duration
            # 理想：每小时少于3次提醒
            if alerts_per_hour <= 3:
                posture_score = 100 * 0.2
            else:
                posture_score = max(0, 100 - (alerts_per_hour - 3) * 10) * 0.2
        else:
            posture_score = 0
        
        # 持续性得分 (10%)
        # 基于学习天数
        if 'study_days' in data:
            # 每周/每月统计
            if 'week' in data:
                # 每周理想学习5-7天
                study_days = data['study_days']
                consistency_score = min(100, (study_days / 5) * 100) * 0.1
            elif 'month' in data:
                # 每月理想学习20-30天
                study_days = data['study_days']
                consistency_score = min(100, (study_days / 20) * 100) * 0.1
            else:
                consistency_score = 100 * 0.1
        else:
            # 每日统计，默认满分
            consistency_score = 100 * 0.1
        
        # 总分
        total_score = focus_score + duration_score + posture_score + consistency_score
        
        return round(total_score, 2)
    
    def calculate_health_score(self, data: Dict[str, Any]) -> float:
        """
        计算健康得分 (0-100)
        
        评分标准：
        - 姿态质量 50%
        - 学习时长适度 30%
        - 休息频率 20%
        
        Args:
            data: 统计数据字典
            
        Returns:
            健康得分 (0-100)
        """
        # 姿态质量得分 (50%)
        total_duration = data.get('total_duration', 0) / 3600  # 转换为小时
        
        if total_duration > 0:
            alerts_per_hour = data.get('posture_alerts', 0) / total_duration if 'posture_alerts' in data else \
                             data.get('total_posture_alerts', 0) / total_duration
            
            # 理想：每小时少于2次提醒
            if alerts_per_hour <= 2:
                posture_score = 100 * 0.5
            else:
                posture_score = max(0, 100 - (alerts_per_hour - 2) * 15) * 0.5
        else:
            posture_score = 100 * 0.5
        
        # 学习时长适度得分 (30%)
        # 避免过度学习
        if 'date' in data:  # 每日统计
            ideal_max = 4  # 每天不超过4小时
        elif 'week' in data:  # 每周统计
            ideal_max = 28  # 每周不超过28小时
        elif 'month' in data:  # 每月统计
            ideal_max = 120  # 每月不超过120小时
        else:
            ideal_max = 4
        
        if total_duration <= ideal_max:
            duration_score = 100 * 0.3
        else:
            # 超过理想时长，健康得分递减
            duration_score = max(0, 100 - (total_duration - ideal_max) * 10) * 0.3
        
        # 休息频率得分 (20%)
        # 基于会话数量，理想情况是多次短会话而非一次长会话
        session_count = data.get('session_count', 0)
        
        if total_duration > 0:
            avg_session_duration = total_duration / session_count if session_count > 0 else total_duration
            
            # 理想：每次会话0.5-1小时
            if 0.5 <= avg_session_duration <= 1:
                rest_score = 100 * 0.2
            elif avg_session_duration < 0.5:
                rest_score = (avg_session_duration / 0.5) * 100 * 0.2
            else:
                rest_score = max(0, 100 - (avg_session_duration - 1) * 20) * 0.2
        else:
            rest_score = 100 * 0.2
        
        # 总分
        total_score = posture_score + duration_score + rest_score
        
        return round(total_score, 2)
    
    def get_time_distribution(self, user_id: int, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        获取学习时间分布
        
        Args:
            user_id: 用户ID
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            
        Returns:
            时间分布列表，每个元素包含小时和时长
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT 
                    CAST(strftime('%H', start_time) AS INTEGER) as hour,
                    SUM(duration) as total_duration
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
                AND status = 'completed'
                GROUP BY hour
                ORDER BY hour
            """, (user_id, start_date, end_date))
            
            return [dict(row) for row in cursor.fetchall()]
            
        finally:
            conn.close()
    
    def get_focus_trend(self, user_id: int, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        获取专注度趋势
        
        Args:
            user_id: 用户ID
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            
        Returns:
            专注度趋势列表，每个元素包含日期和专注度
        """
        # 尝试从缓存获取
        cache_key = f"focus_trend_{user_id}_{start_date}_{end_date}"
        cached_result = self.cache.get_short_term(cache_key)
        if cached_result is not None:
            return cached_result
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT 
                    DATE(start_time) as date,
                    AVG(focus_score) as avg_focus_score
                FROM study_sessions
                WHERE user_id = ?
                AND DATE(start_time) BETWEEN ? AND ?
                AND status = 'completed'
                GROUP BY DATE(start_time)
                ORDER BY date
            """, (user_id, start_date, end_date))
            
            result = [dict(row) for row in cursor.fetchall()]
            
            # 缓存结果（30秒）
            self.cache.set_short_term(cache_key, result)
            
            return result
            
        finally:
            conn.close()
    
    def clear_cache(self):
        """清空所有缓存"""
        self.cache.clear_all()
    
    def get_cache_statistics(self) -> dict:
        """获取缓存统计信息"""
        return self.cache.get_statistics()
