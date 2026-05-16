"""
物体检测结果模型
用于存储客户端上传的YOLO检测结果
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database import Base


class DetectionResult(Base):
    """物体检测结果模型"""

    __tablename__ = "detection_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    session_id = Column(String(36), nullable=True, index=True)  # 本地会话ID（UUID）
    detected_objects = Column(JSON, default=list)  # 检测到的物品列表 ["pen", "phone", ...]
    phone_duration = Column(Integer, default=0)  # 手机使用时长（秒）
    focus_score = Column(Float, default=100.0)  # 基于物品的专注度评分 (0-100)
    phone_detected = Column(Integer, default=0)  # 是否检测到手机 (0/1)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)  # 检测时间
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="detection_results")

    # 索引 - 优化按用户和时间查询
    __table_args__ = (
        Index('idx_detection_user_time', 'user_id', 'timestamp'),
        Index('idx_detection_session', 'session_id'),
    )

    def __repr__(self):
        return f"<DetectionResult(id={self.id}, user_id={self.user_id}, objects={self.detected_objects})>"
