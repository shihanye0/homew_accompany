"""
统计服务
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
import logging

from ..models import StudySession, BehaviorEvent, DailyStatistics

# 配置日志
logger = logging.getLogger(__name__)


def update_daily_statistics(db: Session, user_id: int, session: StudySession):
    """
    更新每日统计数据
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        session: 学习会话
    """
    try:
        logger.info(f"[统计更新] 开始更新用户 {user_id} 的每日统计")
        logger.info(f"[统计更新] 会话ID: {session.id}, 时长: {session.duration}秒, 专注度: {session.focus_score}")
        
        # 获取会话日期
        session_date = session.start_time.date()
        
        # 查找或创建每日统计记录
        daily_stat = db.query(DailyStatistics).filter(
            DailyStatistics.user_id == user_id,
            func.date(DailyStatistics.date) == session_date
        ).first()
        
        if not daily_stat:
            logger.info(f"[统计更新] 创建新的每日统计记录: {session_date}")
            daily_stat = DailyStatistics(
                user_id=user_id,
                date=datetime.combine(session_date, datetime.min.time()),
                total_duration=0,
                avg_focus_score=0
            )
            db.add(daily_stat)
        else:
            logger.info(f"[统计更新] 更新现有每日统计记录: {session_date}")
        
        # 查询当天所有已完成的会话
        all_sessions = db.query(StudySession).filter(
            StudySession.user_id == user_id,
            func.date(StudySession.start_time) == session_date,
            StudySession.status == 'completed'
        ).all()
        
        logger.info(f"[统计更新] 当天共有 {len(all_sessions)} 个已完成会话")
        
        # 重新计算统计数据
        total_duration = sum(s.duration or 0 for s in all_sessions)
        focus_scores = [s.focus_score for s in all_sessions if s.focus_score is not None]
        avg_focus = sum(focus_scores) / len(focus_scores) if focus_scores else 0
        
        # 更新统计记录
        daily_stat.total_duration = total_duration
        daily_stat.avg_focus_score = avg_focus
        
        db.commit()
        
        logger.info(f"[统计更新] ✓ 更新成功")
        logger.info(f"[统计更新]   总时长: {total_duration}秒")
        logger.info(f"[统计更新]   平均专注度: {avg_focus:.2f}")
        
    except Exception as e:
        logger.error(f"[统计更新] ✗ 更新失败: {e}")
        import traceback
        logger.error(traceback.format_exc())
        db.rollback()
        raise


class StatisticsService:
    """统计服务类"""
    
    @staticmethod
    def calculate_daily_stats(db: Session, user_id: int, date: str) -> Dict:
        """计算每日统计"""
        target_date = datetime.strptime(date, '%Y-%m-%d').date()

        # 查询当天的所有会话（包含completed, active, interrupted状态，与客户端一致）
        sessions = db.query(StudySession).filter(
            and_(
                StudySession.user_id == user_id,
                func.date(StudySession.start_time) == target_date,
                StudySession.status.in_(['completed', 'active', 'interrupted'])
            )
        ).all()

        if not sessions:
            return {
                'date': date,
                'total_duration': 0,
                'avg_focus_score': 0,
                'session_count': 0,
                'posture_alerts': 0,
                'efficiency_score': 0,
                'health_score': 0
            }

        # 计算统计数据
        total_duration = sum(s.duration or 0 for s in sessions)
        focus_scores = [s.focus_score for s in sessions if s.focus_score is not None]
        avg_focus = sum(focus_scores) / len(focus_scores) if focus_scores else 0

        # 查询当天的事件（只统计medium和high严重度，与客户端和Web端一致）
        session_ids = [s.id for s in sessions]
        events = db.query(BehaviorEvent).filter(
            and_(
                BehaviorEvent.session_id.in_(session_ids),
                BehaviorEvent.severity.in_(['medium', 'high'])
            )
        ).all() if session_ids else []

        # 统计各类事件
        posture_alerts = len(events)
        head_down = len([e for e in events if e.event_type == 'head_down'])
        laying = len([e for e in events if e.event_type == 'laying'])
        look_around = len([e for e in events if e.event_type == 'look_around'])
        leave_seat = len([e for e in events if e.event_type == 'leave_seat'])
        
        # 计算效率得分
        efficiency_score = StatisticsService._calculate_efficiency_score(
            avg_focus, total_duration, posture_alerts, len(sessions)
        )
        
        # 计算健康得分
        health_score = StatisticsService._calculate_health_score(
            posture_alerts, total_duration, len(sessions)
        )
        
        return {
            'date': date,
            'total_duration': total_duration,
            'focus_duration': int(total_duration * avg_focus / 100) if avg_focus > 0 else 0,
            'avg_focus_score': round(avg_focus, 2),
            'max_focus_score': round(max(focus_scores), 2) if focus_scores else 0,
            'min_focus_score': round(min(focus_scores), 2) if focus_scores else 0,
            'posture_alerts': posture_alerts,
            'head_down_count': head_down,
            'laying_count': laying,
            'look_around_count': look_around,
            'leave_seat_count': leave_seat,
            'efficiency_score': round(efficiency_score, 2),
            'health_score': round(health_score, 2),
            'session_count': len(sessions)
        }
    
    @staticmethod
    def calculate_weekly_stats(db: Session, user_id: int, year: int, week: int) -> Dict:
        """计算每周统计"""
        # 计算周的起止日期
        first_day = datetime.strptime(f'{year}-W{week:02d}-1', '%Y-W%W-%w').date()
        last_day = first_day + timedelta(days=6)
        
        # 查询本周的所有会话
        sessions = db.query(StudySession).filter(
            and_(
                StudySession.user_id == user_id,
                func.date(StudySession.start_time) >= first_day,
                func.date(StudySession.start_time) <= last_day,
                StudySession.status == 'completed'
            )
        ).all()
        
        if not sessions:
            return {
                'year': year,
                'week': week,
                'start_date': first_day.strftime('%Y-%m-%d'),
                'end_date': last_day.strftime('%Y-%m-%d'),
                'total_duration': 0,
                'avg_focus_score': 0,
                'total_posture_alerts': 0,
                'efficiency_score': 0,
                'health_score': 0,
                'study_days': 0
            }
        
        # 计算统计数据
        total_duration = sum(s.duration or 0 for s in sessions)
        focus_scores = [s.focus_score for s in sessions if s.focus_score is not None]
        avg_focus = sum(focus_scores) / len(focus_scores) if focus_scores else 0
        
        # 统计学习天数
        study_dates = set(s.start_time.date() for s in sessions)
        study_days = len(study_dates)
        
        # 查询本周的事件
        session_ids = [s.id for s in sessions]
        events = db.query(BehaviorEvent).filter(
            BehaviorEvent.session_id.in_(session_ids)
        ).all() if session_ids else []
        
        posture_alerts = len(events)
        
        # 计算评分
        efficiency_score = StatisticsService._calculate_efficiency_score(
            avg_focus, total_duration, posture_alerts, study_days
        )
        health_score = StatisticsService._calculate_health_score(
            posture_alerts, total_duration, study_days
        )
        
        return {
            'year': year,
            'week': week,
            'start_date': first_day.strftime('%Y-%m-%d'),
            'end_date': last_day.strftime('%Y-%m-%d'),
            'total_duration': total_duration,
            'avg_focus_score': round(avg_focus, 2),
            'total_posture_alerts': posture_alerts,
            'efficiency_score': round(efficiency_score, 2),
            'health_score': round(health_score, 2),
            'study_days': study_days
        }
    
    @staticmethod
    def calculate_monthly_stats(db: Session, user_id: int, year: int, month: int) -> Dict:
        """计算每月统计"""
        # 计算月的起止日期
        first_day = datetime(year, month, 1).date()
        if month == 12:
            last_day = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        # 查询本月的所有会话
        sessions = db.query(StudySession).filter(
            and_(
                StudySession.user_id == user_id,
                func.date(StudySession.start_time) >= first_day,
                func.date(StudySession.start_time) <= last_day,
                StudySession.status == 'completed'
            )
        ).all()
        
        if not sessions:
            return {
                'year': year,
                'month': month,
                'start_date': first_day.strftime('%Y-%m-%d'),
                'end_date': last_day.strftime('%Y-%m-%d'),
                'total_duration': 0,
                'avg_focus_score': 0,
                'total_posture_alerts': 0,
                'efficiency_score': 0,
                'health_score': 0,
                'study_days': 0
            }
        
        # 计算统计数据
        total_duration = sum(s.duration or 0 for s in sessions)
        focus_scores = [s.focus_score for s in sessions if s.focus_score is not None]
        avg_focus = sum(focus_scores) / len(focus_scores) if focus_scores else 0
        
        # 统计学习天数
        study_dates = set(s.start_time.date() for s in sessions)
        study_days = len(study_dates)
        
        # 查询本月的事件
        session_ids = [s.id for s in sessions]
        events = db.query(BehaviorEvent).filter(
            BehaviorEvent.session_id.in_(session_ids)
        ).all() if session_ids else []
        
        posture_alerts = len(events)
        
        # 计算评分
        efficiency_score = StatisticsService._calculate_efficiency_score(
            avg_focus, total_duration, posture_alerts, study_days
        )
        health_score = StatisticsService._calculate_health_score(
            posture_alerts, total_duration, study_days
        )
        
        return {
            'year': year,
            'month': month,
            'start_date': first_day.strftime('%Y-%m-%d'),
            'end_date': last_day.strftime('%Y-%m-%d'),
            'total_duration': total_duration,
            'avg_focus_score': round(avg_focus, 2),
            'total_posture_alerts': posture_alerts,
            'efficiency_score': round(efficiency_score, 2),
            'health_score': round(health_score, 2),
            'study_days': study_days
        }
    
    @staticmethod
    def get_focus_trend(db: Session, user_id: int, start_date: str, end_date: str) -> List[Dict]:
        """获取专注度趋势"""
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # 查询时间范围内的会话
        sessions = db.query(StudySession).filter(
            and_(
                StudySession.user_id == user_id,
                func.date(StudySession.start_time) >= start,
                func.date(StudySession.start_time) <= end,
                StudySession.status == 'completed'
            )
        ).all()
        
        # 按日期分组计算平均专注度
        date_focus = {}
        for session in sessions:
            date_key = session.start_time.date().strftime('%Y-%m-%d')
            if date_key not in date_focus:
                date_focus[date_key] = []
            if session.focus_score is not None:
                date_focus[date_key].append(session.focus_score)
        
        # 生成趋势数据
        trend = []
        current = start
        while current <= end:
            date_str = current.strftime('%Y-%m-%d')
            scores = date_focus.get(date_str, [])
            avg_score = sum(scores) / len(scores) if scores else 0
            trend.append({
                'date': date_str,
                'focus_score': round(avg_score, 2)
            })
            current += timedelta(days=1)
        
        return trend
    
    @staticmethod
    def get_time_distribution(db: Session, user_id: int, start_date: str, end_date: str) -> List[Dict]:
        """获取学习时间分布"""
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        
        # 查询时间范围内的会话
        sessions = db.query(StudySession).filter(
            and_(
                StudySession.user_id == user_id,
                StudySession.start_time >= start,
                StudySession.start_time < end,
                StudySession.status == 'completed'
            )
        ).all()
        
        # 统计每小时的学习时长
        hour_duration = {}
        for session in sessions:
            if session.duration:
                hour = session.start_time.hour
                date_str = session.start_time.date().strftime('%Y-%m-%d')
                key = f"{date_str}_{hour:02d}"
                hour_duration[key] = hour_duration.get(key, 0) + session.duration
        
        # 生成分布数据
        distribution = []
        for key, duration in hour_duration.items():
            date_str, hour_str = key.split('_')
            distribution.append({
                'date': date_str,
                'hour': int(hour_str),
                'duration': duration
            })
        
        return distribution
    
    @staticmethod
    def _calculate_efficiency_score(avg_focus: float, total_duration: int, 
                                    posture_alerts: int, study_days: int) -> float:
        """计算学习效率得分"""
        # 专注度得分 (40%)
        focus_score = avg_focus * 0.4
        
        # 时长得分 (30%)
        ideal_duration = 7200 * study_days  # 每天2小时
        duration_ratio = min(total_duration / ideal_duration, 1.0) if ideal_duration > 0 else 0
        duration_score = duration_ratio * 100 * 0.3
        
        # 姿态得分 (20%)
        posture_penalty = min(posture_alerts * 2, 100)
        posture_score = max(0, 100 - posture_penalty) * 0.2
        
        # 持续性得分 (10%)
        continuity_score = min(study_days * 10, 100) * 0.1
        
        return focus_score + duration_score + posture_score + continuity_score
    
    @staticmethod
    def _calculate_health_score(posture_alerts: int, total_duration: int, study_days: int) -> float:
        """计算健康得分"""
        # 姿态质量 (50%)
        posture_penalty = min(posture_alerts * 3, 100)
        posture_score = max(0, 100 - posture_penalty) * 0.5
        
        # 时长适度 (30%)
        ideal_duration = 7200 * study_days  # 每天2小时
        if total_duration == 0:
            duration_score = 0
        elif total_duration <= ideal_duration:
            duration_score = (total_duration / ideal_duration) * 100 * 0.3
        else:
            # 超过理想时长扣分
            over_ratio = (total_duration - ideal_duration) / ideal_duration
            duration_score = max(0, 100 - over_ratio * 50) * 0.3
        
        # 休息频率 (20%) - 基于会话数
        ideal_sessions = study_days * 3  # 每天3个会话
        rest_score = min(study_days / ideal_sessions * 100, 100) * 0.2 if ideal_sessions > 0 else 0
        
        return posture_score + duration_score + rest_score
    
    @staticmethod
    def get_month_daily_data(db: Session, user_id: int, year: int, month: int) -> Dict:
        """获取月度每日数据（用于日历展示）"""
        # 计算月的起止日期
        first_day = datetime(year, month, 1).date()
        if month == 12:
            last_day = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        # 查询本月的所有会话
        sessions = db.query(StudySession).filter(
            and_(
                StudySession.user_id == user_id,
                func.date(StudySession.start_time) >= first_day,
                func.date(StudySession.start_time) <= last_day,
                StudySession.status == 'completed'
            )
        ).all()
        
        # 按日期分组统计
        daily_data = {}
        for session in sessions:
            date_key = session.start_time.date().strftime('%Y-%m-%d')
            if date_key not in daily_data:
                daily_data[date_key] = {
                    'date': date_key,
                    'total_duration': 0,
                    'focus_scores': [],
                    'session_count': 0
                }
            
            daily_data[date_key]['total_duration'] += session.duration or 0
            if session.focus_score is not None:
                daily_data[date_key]['focus_scores'].append(session.focus_score)
            daily_data[date_key]['session_count'] += 1
        
        # 计算平均专注度
        result = []
        for date_key, data in daily_data.items():
            avg_focus = (
                sum(data['focus_scores']) / len(data['focus_scores'])
                if data['focus_scores'] else 0
            )
            result.append({
                'date': data['date'],
                'total_duration': data['total_duration'],
                'avg_focus_score': round(avg_focus, 2),
                'session_count': data['session_count']
            })
        
        # 按日期排序
        result.sort(key=lambda x: x['date'])
        
        return {'daily_data': result}
