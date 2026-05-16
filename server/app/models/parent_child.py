"""
父母-孩子关联模型
"""

from sqlalchemy import Column, Integer, ForeignKey, DateTime, String
from sqlalchemy.orm import relationship
from datetime import datetime

from ..database import Base


class ParentChild(Base):
    """父母-孩子关联模型"""
    
    __tablename__ = "parent_child"
    
    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    child_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    relationship_type = Column(String(20), default="parent")  # parent, guardian, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    parent = relationship("User", foreign_keys=[parent_id])
    child = relationship("User", foreign_keys=[child_id])
    
    def __repr__(self):
        return f"<ParentChild(parent_id={self.parent_id}, child_id={self.child_id})>"
