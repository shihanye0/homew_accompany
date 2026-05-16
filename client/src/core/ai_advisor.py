"""
AI智能建议引擎
基于规则生成学习建议
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from ..data.local_db import DatabaseManager


class Suggestion:
    """建议定义"""
    
    def __init__(self, id: str, title: str, description: str, 
                 priority: str, category: str, action: str):
        self.id = id
        self.title = title
        self.description = description
        self.priority = priority  # high, medium, low
        self.category = category  # focus, behavior, health, study
        self.action = action  # 建议的具体行动


class AIAdvisor:
    """AI智能建议引擎"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
        
    def generate_suggestions(self, user_id: int) -> List[Dict]:
        """
        生成所有建议
        返回建议列表，按优先级排序
        """
        suggestions = []
        
        # 1. 专注度建议
        suggestions.extend(self._check_focus_suggestions(user_id))
        
        # 2. 学习时长建议
        suggestions.extend(self._check_duration_suggestions(user_id))
        
        # 3. 异常行为建议
        suggestions.extend(self._check_behavior_suggestions(user_id))
        
        # 4. 姿势建议
        suggestions.extend(self._check_posture_suggestions(user_id))
        
        # 5. 休息建议
        suggestions.extend(self._check_rest_suggestions(user_id))
        
        # 6. 学习习惯建议
        suggestions.extend(self._check_habit_suggestions(user_id))
        
        # 按优先级排序
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        suggestions.sort(key=lambda x: priority_order.get(x['priority'], 3))
        
        return suggestions
    
    def _check_focus_suggestions(self, user_id: int) -> List[Dict]:
        """检查专注度相关建议"""
        suggestions = []
        
        # 获取最近7天的平均专注度
        query = """
            SELECT AVG(focus_score) as avg_focus
            FROM study_sessions
            WHERE user_id = ? 
            AND DATE(start_time) >= DATE('now', '-7 days')
            AND end_time IS NOT NULL
        """
        result = self.db.execute_query(query, (user_id,))
        
        if result and result[0]['avg_focus']:
            avg_focus = result[0]['avg_focus']
            
            if avg_focus < 70:
                suggestions.append({
                    'id': 'focus_low',
                    'title': '专注度偏低',
                    'description': f'最近7天平均专注度为{avg_focus:.1f}%，建议调整学习环境，减少干扰源。',
                    'priority': 'high',
                    'category': 'focus',
                    'action': '尝试关闭手机通知、选择安静的学习环境、使用番茄工作法',
                    'data': {'avg_focus': avg_focus}
                })
            elif avg_focus < 80:
                suggestions.append({
                    'id': 'focus_medium',
                    'title': '专注度有提升空间',
                    'description': f'最近7天平均专注度为{avg_focus:.1f}%，可以进一步优化。',
                    'priority': 'medium',
                    'category': 'focus',
                    'action': '保持当前学习状态，尝试延长单次学习时间',
                    'data': {'avg_focus': avg_focus}
                })
        
        return suggestions
    
    def _check_duration_suggestions(self, user_id: int) -> List[Dict]:
        """检查学习时长建议"""
        suggestions = []
        
        # 获取今日学习时长
        query = """
            SELECT COALESCE(SUM(duration), 0) as total_duration
            FROM study_sessions
            WHERE user_id = ? 
            AND DATE(start_time) = DATE('now')
            AND end_time IS NOT NULL
        """
        result = self.db.execute_query(query, (user_id,))
        
        if result:
            total_duration = result[0]['total_duration']
            total_minutes = total_duration / 60
            
            if total_minutes > 120:  # 超过2小时
                suggestions.append({
                    'id': 'duration_long',
                    'title': '注意休息',
                    'description': f'今日已学习{total_minutes:.0f}分钟，建议适当休息，避免过度疲劳。',
                    'priority': 'high',
                    'category': 'health',
                    'action': '每学习45分钟休息10-15分钟，做眼保健操或简单运动',
                    'data': {'total_minutes': total_minutes}
                })
            elif total_minutes < 30:  # 少于30分钟
                suggestions.append({
                    'id': 'duration_short',
                    'title': '增加学习时间',
                    'description': f'今日仅学习{total_minutes:.0f}分钟，建议增加学习时长。',
                    'priority': 'medium',
                    'category': 'study',
                    'action': '制定学习计划，每天至少学习1小时',
                    'data': {'total_minutes': total_minutes}
                })
        
        return suggestions
    
    def _check_behavior_suggestions(self, user_id: int) -> List[Dict]:
        """检查异常行为建议"""
        suggestions = []
        
        # 获取最近7天的异常行为统计
        query = """
            SELECT event_type, COUNT(*) as count
            FROM behavior_events
            WHERE session_id IN (
                SELECT id FROM study_sessions 
                WHERE user_id = ? 
                AND DATE(start_time) >= DATE('now', '-7 days')
            )
            GROUP BY event_type
            ORDER BY count DESC
            LIMIT 3
        """
        result = self.db.execute_query(query, (user_id,))
        
        if result:
            for row in result:
                event_type = row['event_type']
                count = row['count']
                
                if count > 50:  # 频繁发生
                    if event_type == 'leave_seat':
                        suggestions.append({
                            'id': 'behavior_leave_seat',
                            'title': '频繁离开座位',
                            'description': f'最近7天离开座位{count}次，建议减少离开频率。',
                            'priority': 'medium',
                            'category': 'behavior',
                            'action': '学习前准备好所需物品，减少不必要的走动',
                            'data': {'event_type': event_type, 'count': count}
                        })
                    elif event_type == 'look_around':
                        suggestions.append({
                            'id': 'behavior_look_around',
                            'title': '注意力分散',
                            'description': f'最近7天东张西望{count}次，建议提高专注度。',
                            'priority': 'medium',
                            'category': 'focus',
                            'action': '使用专注力训练方法，如番茄工作法',
                            'data': {'event_type': event_type, 'count': count}
                        })
        
        return suggestions
    
    def _check_posture_suggestions(self, user_id: int) -> List[Dict]:
        """检查姿势建议"""
        suggestions = []
        
        # 获取最近7天的低头次数
        query = """
            SELECT COUNT(*) as count
            FROM behavior_events
            WHERE session_id IN (
                SELECT id FROM study_sessions 
                WHERE user_id = ? 
                AND DATE(start_time) >= DATE('now', '-7 days')
            )
            AND event_type = 'head_down'
        """
        result = self.db.execute_query(query, (user_id,))
        
        if result and result[0]['count'] > 30:
            count = result[0]['count']
            suggestions.append({
                'id': 'posture_head_down',
                'title': '注意坐姿',
                'description': f'最近7天低头{count}次，长期低头可能影响颈椎健康。',
                'priority': 'high',
                'category': 'health',
                'action': '调整座椅和显示器高度，保持正确坐姿，每30分钟活动颈部',
                'data': {'count': count}
            })
        
        return suggestions
    
    def _check_rest_suggestions(self, user_id: int) -> List[Dict]:
        """检查休息建议"""
        suggestions = []
        
        # 获取最长连续学习时间
        query = """
            SELECT MAX(duration) as max_duration
            FROM study_sessions
            WHERE user_id = ? 
            AND DATE(start_time) >= DATE('now', '-7 days')
            AND end_time IS NOT NULL
        """
        result = self.db.execute_query(query, (user_id,))
        
        if result and result[0]['max_duration']:
            max_duration = result[0]['max_duration']
            max_minutes = max_duration / 60
            
            if max_minutes > 90:  # 超过90分钟
                suggestions.append({
                    'id': 'rest_needed',
                    'title': '建议定时休息',
                    'description': f'最长单次学习{max_minutes:.0f}分钟，建议每45-60分钟休息一次。',
                    'priority': 'medium',
                    'category': 'health',
                    'action': '设置定时提醒，每45分钟休息5-10分钟',
                    'data': {'max_minutes': max_minutes}
                })
        
        return suggestions
    
    def _check_habit_suggestions(self, user_id: int) -> List[Dict]:
        """检查学习习惯建议"""
        suggestions = []
        
        # 检查连续学习天数
        query = """
            SELECT DISTINCT DATE(start_time) as study_date
            FROM study_sessions
            WHERE user_id = ? AND end_time IS NOT NULL
            ORDER BY study_date DESC
        """
        result = self.db.execute_query(query, (user_id,))
        
        if result:
            # 计算连续天数
            streak = 0
            today = datetime.now().date()
            
            for i, row in enumerate(result):
                study_date = datetime.strptime(row['study_date'], '%Y-%m-%d').date()
                expected_date = today - timedelta(days=i)
                
                if study_date == expected_date:
                    streak += 1
                else:
                    break
            
            if streak == 0:
                suggestions.append({
                    'id': 'habit_no_streak',
                    'title': '建立学习习惯',
                    'description': '今天还没有学习记录，建议每天坚持学习。',
                    'priority': 'low',
                    'category': 'study',
                    'action': '制定每日学习计划，培养学习习惯',
                    'data': {'streak': streak}
                })
            elif streak >= 7:
                suggestions.append({
                    'id': 'habit_good_streak',
                    'title': '保持良好习惯',
                    'description': f'已连续学习{streak}天，继续保持！',
                    'priority': 'low',
                    'category': 'study',
                    'action': '继续保持当前学习节奏',
                    'data': {'streak': streak}
                })
        
        return suggestions
    
    def mark_suggestion_adopted(self, user_id: int, suggestion_id: str) -> bool:
        """
        标记建议为已采纳
        """
        query = """
            INSERT OR REPLACE INTO suggestion_history
            (user_id, suggestion_id, adopted_at, status)
            VALUES (?, ?, ?, 'adopted')
        """
        try:
            self.db.execute_update(query, (user_id, suggestion_id, datetime.now().isoformat()))
            return True
        except Exception as e:
            print(f"标记建议失败: {e}")
            return False
    
    def get_suggestion_history(self, user_id: int, limit: int = 50) -> List[Dict]:
        """
        获取建议历史
        """
        query = """
            SELECT * FROM suggestion_history
            WHERE user_id = ?
            ORDER BY adopted_at DESC
            LIMIT ?
        """
        result = self.db.execute_query(query, (user_id, limit))
        return [dict(row) for row in result] if result else []
