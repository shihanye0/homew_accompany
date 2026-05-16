"""
统计数据模型
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Date, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database import Base


class DailyStatistics(Base):
    """每日统计模型"""
    
    __tablename__ = "daily_statistics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(Date, nullable=False)
    
    # 时长统计
    total_duration = Column(Integer, default=0)  # 总学习时长（秒）
    focus_duration = Column(Integer, default=0)  # 专注时长（秒）
    
    # 专注度统计
    avg_focus_score = Column(Float, default=0.0)  # 平均专注度
    max_focus_score = Column(Float, default=0.0)  # 最高专注度
    min_focus_score = Column(Float, default=0.0)  # 最低专注度
    
    # 姿态统计
    posture_alerts = Column(Integer, default=0)  # 姿态提醒次数
    head_down_count = Column(Integer, default=0)  # 低头次数
    laying_count = Column(Integer, default=0)  # 趴桌次数
    look_around_count = Column(Integer, default=0)  # 东张西望次数
    leave_seat_count = Column(Integer, default=0)  # 离座次数
    
    # 评分
    efficiency_score = Column(Float, default=0.0)  # 学习效率得分
    health_score = Column(Float, default=0.0)  # 健康得分
    
    # 会话统计
    session_count = Column(Integer, default=0)  # 学习会话数
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="daily_stats")
    
    # 唯一约束和复合索引
    __table_args__ = (
        UniqueConstraint('user_id', 'date', name='uq_user_date'),
        Index('idx_user_date', 'user_id', 'date'),  # 优化按用户和日期查询
    )
    
    def __repr__(self):
        return f"<DailyStatistics(user_id={self.user_id}, date={self.date})>"
