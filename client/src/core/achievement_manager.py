"""
学习成就管理器
管理成就的定义、检查和解锁
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from ..data.local_db import LocalDatabase


class Achievement:
    """成就定义"""
    
    def __init__(self, id: str, name: str, description: str, 
                 category: str, icon: str, points: int,
                 check_func: callable):
        self.id = id
        self.name = name
        self.description = description
        self.category = category  # 时长、连续、专注、改进、里程碑
        self.icon = icon
        self.points = points
        self.check_func = check_func
        
    def check(self, db: LocalDatabase, user_id: int) -> Tuple[bool, float]:
        """
        检查成就是否达成
        返回: (是否达成, 进度百分比)
        """
        return self.check_func(db, user_id)


class AchievementManager:
    """成就管理器"""
    
    def __init__(self, db: LocalDatabase):
        self.db = db
        self.achievements = self._define_achievements()
        
    def _define_achievements(self) -> List[Achievement]:
        """定义所有成就"""
        achievements = []
        
        # 时长成就
        achievements.extend([
            Achievement(
                id="duration_1h",
                name="初学者",
                description="累计学习1小时",
                category="时长",
                icon="⏱️",
                points=10,
                check_func=lambda db, uid: self._check_total_duration(db, uid, 3600)
            ),
            Achievement(
                id="duration_10h",
                name="勤奋学习者",
                description="累计学习10小时",
                category="时长",
                icon="📚",
                points=50,
                check_func=lambda db, uid: self._check_total_duration(db, uid, 36000)
            ),
            Achievement(
                id="duration_50h",
                name="学习达人",
                description="累计学习50小时",
                category="时长",
                icon="🎓",
                points=200,
                check_func=lambda db, uid: self._check_total_duration(db, uid, 180000)
            ),
            Achievement(
                id="duration_100h",
                name="学习大师",
                description="累计学习100小时",
                category="时长",
                icon="👑",
                points=500,
                check_func=lambda db, uid: self._check_total_duration(db, uid, 360000)
            ),
        ])
        
        # 连续成就
        achievements.extend([
            Achievement(
                id="streak_3d",
                name="三日坚持",
                description="连续学习3天",
                category="连续",
                icon="🔥",
                points=30,
                check_func=lambda db, uid: self._check_streak(db, uid, 3)
            ),
            Achievement(
                id="streak_7d",
                name="一周坚持",
                description="连续学习7天",
                category="连续",
                icon="💪",
                points=70,
                check_func=lambda db, uid: self._check_streak(db, uid, 7)
            ),
            Achievement(
                id="streak_30d",
                name="月度坚持",
                description="连续学习30天",
                category="连续",
                icon="🏆",
                points=300,
                check_func=lambda db, uid: self._check_streak(db, uid, 30)
            ),
        ])
        
        # 专注成就
        achievements.extend([
            Achievement(
                id="focus_90",
                name="专注之星",
                description="单次学习专注度达到90%",
                category="专注",
                icon="⭐",
                points=40,
                check_func=lambda db, uid: self._check_high_focus(db, uid, 90)
            ),
            Achievement(
                id="focus_95",
                name="超级专注",
                description="单次学习专注度达到95%",
                category="专注",
                icon="🌟",
                points=80,
                check_func=lambda db, uid: self._check_high_focus(db, uid, 95)
            ),
        ])
        
        # 改进成就
        achievements.extend([
            Achievement(
                id="improve_behavior",
                name="行为改善",
                description="异常行为减少50%",
                category="改进",
                icon="📈",
                points=100,
                check_func=lambda db, uid: self._check_behavior_improvement(db, uid, 0.5)
            ),
            Achievement(
                id="improve_posture",
                name="姿势改善",
                description="低头次数减少50%",
                category="改进",
                icon="🧘",
                points=80,
                check_func=lambda db, uid: self._check_posture_improvement(db, uid, 0.5)
            ),
        ])
        
        # 里程碑成就
        achievements.extend([
            Achievement(
                id="milestone_10",
                name="十次学习",
                description="完成10个学习会话",
                category="里程碑",
                icon="🎯",
                points=20,
                check_func=lambda db, uid: self._check_session_count(db, uid, 10)
            ),
            Achievement(
                id="milestone_50",
                name="五十次学习",
                description="完成50个学习会话",
                category="里程碑",
                icon="🎪",
                points=100,
                check_func=lambda db, uid: self._check_session_count(db, uid, 50)
            ),
            Achievement(
                id="milestone_100",
                name="百次学习",
                description="完成100个学习会话",
                category="里程碑",
                icon="🎊",
                points=250,
                check_func=lambda db, uid: self._check_session_count(db, uid, 100)
            ),
        ])
        
        return achievements
    
    def _check_total_duration(self, db: LocalDatabase, user_id: int, 
                             target_seconds: int) -> Tuple[bool, float]:
        """检查累计学习时长"""
        query = """
            SELECT COALESCE(SUM(duration), 0) as total_duration
            FROM sessions
            WHERE user_id = ? AND end_time IS NOT NULL
        """
        result = db.execute_query(query, (user_id,))
        if result:
            total_duration = result[0]['total_duration']
            progress = min(total_duration / target_seconds, 1.0)
            return (total_duration >= target_seconds, progress)
        return (False, 0.0)
    
    def _check_streak(self, db: LocalDatabase, user_id: int, 
                     target_days: int) -> Tuple[bool, float]:
        """检查连续学习天数"""
        query = """
            SELECT DISTINCT DATE(start_time) as study_date
            FROM sessions
            WHERE user_id = ? AND end_time IS NOT NULL
            ORDER BY study_date DESC
        """
        result = db.execute_query(query, (user_id,))
        
        if not result:
            return (False, 0.0)
        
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
        
        progress = min(streak / target_days, 1.0)
        return (streak >= target_days, progress)
    
    def _check_high_focus(self, db: LocalDatabase, user_id: int, 
                         target_score: float) -> Tuple[bool, float]:
        """检查高专注度会话"""
        query = """
            SELECT MAX(average_focus_score) as max_focus
            FROM sessions
            WHERE user_id = ? AND end_time IS NOT NULL
        """
        result = db.execute_query(query, (user_id,))
        
        if result and result[0]['max_focus']:
            max_focus = result[0]['max_focus']
            progress = min(max_focus / target_score, 1.0)
            return (max_focus >= target_score, progress)
        return (False, 0.0)
    
    def _check_behavior_improvement(self, db: LocalDatabase, user_id: int, 
                                   target_reduction: float) -> Tuple[bool, float]:
        """检查异常行为改善"""
        # 比较最近7天和之前7天的异常行为次数
        query = """
            SELECT 
                SUM(CASE WHEN DATE(timestamp) >= DATE('now', '-7 days') THEN 1 ELSE 0 END) as recent_count,
                SUM(CASE WHEN DATE(timestamp) >= DATE('now', '-14 days') AND DATE(timestamp) < DATE('now', '-7 days') THEN 1 ELSE 0 END) as previous_count
            FROM behavior_events
            WHERE user_id = ?
        """
        result = db.execute_query(query, (user_id,))
        
        if result and result[0]['previous_count'] and result[0]['previous_count'] > 0:
            recent = result[0]['recent_count'] or 0
            previous = result[0]['previous_count']
            reduction = (previous - recent) / previous
            progress = min(reduction / target_reduction, 1.0)
            return (reduction >= target_reduction, max(progress, 0.0))
        return (False, 0.0)
    
    def _check_posture_improvement(self, db: LocalDatabase, user_id: int, 
                                  target_reduction: float) -> Tuple[bool, float]:
        """检查姿势改善（低头次数减少）"""
        query = """
            SELECT 
                SUM(CASE WHEN DATE(timestamp) >= DATE('now', '-7 days') THEN 1 ELSE 0 END) as recent_count,
                SUM(CASE WHEN DATE(timestamp) >= DATE('now', '-14 days') AND DATE(timestamp) < DATE('now', '-7 days') THEN 1 ELSE 0 END) as previous_count
            FROM behavior_events
            WHERE user_id = ? AND behavior_type = '低头'
        """
        result = db.execute_query(query, (user_id,))
        
        if result and result[0]['previous_count'] and result[0]['previous_count'] > 0:
            recent = result[0]['recent_count'] or 0
            previous = result[0]['previous_count']
            reduction = (previous - recent) / previous
            progress = min(reduction / target_reduction, 1.0)
            return (reduction >= target_reduction, max(progress, 0.0))
        return (False, 0.0)
    
    def _check_session_count(self, db: LocalDatabase, user_id: int, 
                            target_count: int) -> Tuple[bool, float]:
        """检查学习会话次数"""
        query = """
            SELECT COUNT(*) as session_count
            FROM sessions
            WHERE user_id = ? AND end_time IS NOT NULL
        """
        result = db.execute_query(query, (user_id,))
        
        if result:
            count = result[0]['session_count']
            progress = min(count / target_count, 1.0)
            return (count >= target_count, progress)
        return (False, 0.0)
    
    def check_all_achievements(self, user_id: int) -> List[Dict]:
        """
        检查所有成就状态
        返回成就列表，包含解锁状态和进度
        """
        results = []
        
        for achievement in self.achievements:
            unlocked, progress = achievement.check(self.db, user_id)
            
            # 检查数据库中是否已记录解锁
            query = """
                SELECT unlocked_at FROM achievements
                WHERE user_id = ? AND achievement_id = ?
            """
            db_result = self.db.execute_query(query, (user_id, achievement.id))
            
            unlocked_at = None
            if db_result and db_result[0]['unlocked_at']:
                unlocked_at = db_result[0]['unlocked_at']
            
            results.append({
                'id': achievement.id,
                'name': achievement.name,
                'description': achievement.description,
                'category': achievement.category,
                'icon': achievement.icon,
                'points': achievement.points,
                'unlocked': unlocked,
                'progress': progress,
                'unlocked_at': unlocked_at
            })
        
        return results
    
    def unlock_achievement(self, user_id: int, achievement_id: str) -> bool:
        """
        解锁成就（记录到数据库）
        返回是否是新解锁
        """
        # 检查是否已解锁
        query = """
            SELECT id FROM achievements
            WHERE user_id = ? AND achievement_id = ?
        """
        result = self.db.execute_query(query, (user_id, achievement_id))
        
        if result:
            return False  # 已经解锁过
        
        # 记录解锁
        query = """
            INSERT INTO achievements (user_id, achievement_id, unlocked_at)
            VALUES (?, ?, ?)
        """
        self.db.execute_update(query, (user_id, achievement_id, datetime.now().isoformat()))
        return True
    
    def get_unlocked_achievements(self, user_id: int) -> List[Dict]:
        """获取已解锁的成就"""
        all_achievements = self.check_all_achievements(user_id)
        return [a for a in all_achievements if a['unlocked']]
    
    def get_total_points(self, user_id: int) -> int:
        """获取总成就点数"""
        unlocked = self.get_unlocked_achievements(user_id)
        return sum(a['points'] for a in unlocked)
    
    def get_achievements_by_category(self, user_id: int) -> Dict[str, List[Dict]]:
        """按类别获取成就"""
        all_achievements = self.check_all_achievements(user_id)
        
        categories = {}
        for achievement in all_achievements:
            category = achievement['category']
            if category not in categories:
                categories[category] = []
            categories[category].append(achievement)
        
        return categories
    
    def check_and_unlock_new_achievements(self, user_id: int) -> List[Dict]:
        """
        检查并解锁新达成的成就
        返回新解锁的成就列表
        """
        newly_unlocked = []
        
        for achievement in self.achievements:
            unlocked, _ = achievement.check(self.db, user_id)
            
            if unlocked:
                is_new = self.unlock_achievement(user_id, achievement.id)
                if is_new:
                    newly_unlocked.append({
                        'id': achievement.id,
                        'name': achievement.name,
                        'description': achievement.description,
                        'icon': achievement.icon,
                        'points': achievement.points
                    })
        
        return newly_unlocked
