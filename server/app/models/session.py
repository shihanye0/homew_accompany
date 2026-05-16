"""
学习会话模型
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import json

from ..database import Base


class StudySession(Base):
    """学习会话模型"""
    
    __tablename__ = "study_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)  # 添加索引
    local_session_id = Column(String(100), unique=True, nullable=True, index=True)  # 本地会话ID（UUID）
    start_time = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)  # 添加索引
    end_time = Column(DateTime, nullable=True)
    duration = Column(Integer, nullable=True)  # 秒
    focus_score = Column(Float, nullable=True)  # 平均专注度得分 (5分钟)
    realtime_focus = Column(Float, default=0.0)  # 实时专注度得分 (1分钟)
    status = Column(String(20), default="active")  # active/completed/aborted
    last_activity_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # 最后活动时间（用于在线状态判断）
    current_posture = Column(String(100), default="未检测")  # 当前姿态
    posture_stats = Column(Text, default='{}')  # 姿态统计 (JSON)
    focus_trend = Column(Text, default='[]')  # 专注度趋势 (JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="sessions")
    events = relationship("BehaviorEvent", back_populates="session", cascade="all, delete-orphan")
    
    # 复合索引 - 优化按用户和时间查询
    __table_args__ = (
        Index('idx_user_start_time', 'user_id', 'start_time'),
        Index('idx_user_end_time', 'user_id', 'end_time'),
        Index('idx_user_status', 'user_id', 'status'),
    )
    
    def get_posture_stats(self) -> dict:
        """获取姿态统计字典"""
        try:
            return json.loads(self.posture_stats) if self.posture_stats else {}
        except:
            return {}
    
    def set_posture_stats(self, stats: dict):
        """设置姿态统计"""
        self.posture_stats = json.dumps(stats, ensure_ascii=False)
    
    def get_focus_trend(self) -> list:
        """获取专注度趋势列表"""
        try:
            return json.loads(self.focus_trend) if self.focus_trend else []
        except:
            return []
    
    def set_focus_trend(self, trend: list):
        """设置专注度趋势"""
        self.focus_trend = json.dumps(trend, ensure_ascii=False)
    
    def __repr__(self):
        return f"<StudySession(id={self.id}, user_id={self.user_id}, status='{self.status}')>"

