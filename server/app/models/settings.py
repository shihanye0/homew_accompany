"""
用户设置模型
"""

from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import json

from ..database import Base


class UserSettings(Base):
    """用户设置模型"""
    
    __tablename__ = "user_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # 通知设置
    alert_threshold = Column(Integer, default=5, nullable=False, comment="异常行为提醒阈值")
    focus_threshold = Column(Float, default=60.0, nullable=False, comment="专注度警告阈值")
    enable_sound = Column(Boolean, default=True, nullable=False, comment="启用声音提醒")
    enable_desktop_notification = Column(Boolean, default=True, nullable=False, comment="启用桌面通知")
    enable_email = Column(Boolean, default=False, nullable=False, comment="启用邮件通知")
    
    # 提醒设置
    study_duration_reminder = Column(Integer, default=45, nullable=False, comment="学习时长提醒（分钟）")
    break_reminder = Column(Integer, default=10, nullable=False, comment="休息提醒间隔（分钟）")
    posture_reminder = Column(Boolean, default=True, nullable=False, comment="姿势提醒")
    
    # 显示偏好
    theme = Column(String(20), default="light", nullable=False, comment="主题（light/dark）")
    language = Column(String(10), default="zh-CN", nullable=False, comment="语言")
    timezone = Column(String(50), default="Asia/Shanghai", nullable=False, comment="时区")
    
    # 其他设置（JSON格式存储扩展设置）
    extra_settings = Column(Text, nullable=True, comment="扩展设置（JSON）")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = relationship("User", backref="settings")
    
    def __repr__(self):
        return f"<UserSettings(user_id={self.user_id})>"
    
    def get_extra_settings(self):
        """获取扩展设置"""
        if self.extra_settings:
            try:
                return json.loads(self.extra_settings)
            except:
                return {}
        return {}
    
    def set_extra_settings(self, settings_dict):
        """设置扩展设置"""
        self.extra_settings = json.dumps(settings_dict, ensure_ascii=False)
