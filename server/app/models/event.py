"""
行为事件模型
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database import Base


class BehaviorEvent(Base):
    """行为事件模型"""
    
    __tablename__ = "behavior_events"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("study_sessions.id"), nullable=False)
    event_type = Column(String(50), nullable=False)  # head_down/laying/look_around/leave_seat
    severity = Column(String(20), nullable=False)  # low/medium/high
    duration = Column(Integer, nullable=True)  # 秒
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    event_metadata = Column(Text, nullable=True)  # JSON格式的额外信息
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    session = relationship("StudySession", back_populates="events")
    
    def __repr__(self):
        return f"<BehaviorEvent(id={self.id}, type='{self.event_type}', severity='{self.severity}')>"
