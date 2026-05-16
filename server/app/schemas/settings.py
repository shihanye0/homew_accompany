"""
设置相关的Pydantic模式
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class MonthlyGoal(BaseModel):
    """月度目标"""
    year: int = Field(..., description="年份")
    month: int = Field(..., ge=1, le=12, description="月份")
    target_hours: int = Field(60, ge=1, le=300, description="学习时长目标（小时）")
    target_days: int = Field(20, ge=1, le=31, description="学习天数目标")
    target_focus_score: Optional[float] = Field(None, ge=0, le=100, description="目标专注分数")


class SettingsBase(BaseModel):
    """设置基础模式"""
    # 通知设置
    alert_threshold: int = Field(5, ge=1, le=20, description="异常行为提醒阈值")
    focus_threshold: float = Field(60.0, ge=0, le=100, description="专注度警告阈值")
    enable_sound: bool = Field(True, description="启用声音提醒")
    enable_desktop_notification: bool = Field(True, description="启用桌面通知")
    enable_email: bool = Field(False, description="启用邮件通知")

    # 提醒设置
    study_duration_reminder: int = Field(45, ge=5, le=120, description="学习时长提醒（分钟）")
    break_reminder: int = Field(10, ge=5, le=60, description="休息提醒间隔（分钟）")
    posture_reminder: bool = Field(True, description="姿势提醒")

    # 显示偏好
    theme: str = Field("light", description="主题（light/dark）")
    language: str = Field("zh-CN", description="语言")
    timezone: str = Field("Asia/Shanghai", description="时区")

    # 扩展设置
    extra_settings: Optional[Dict[str, Any]] = Field(None, description="扩展设置")


class SettingsCreate(SettingsBase):
    """设置创建模式"""
    pass


class SettingsUpdate(BaseModel):
    """设置更新模式（所有字段可选）"""
    # 通知设置
    alert_threshold: Optional[int] = Field(None, ge=1, le=20)
    focus_threshold: Optional[float] = Field(None, ge=0, le=100)
    enable_sound: Optional[bool] = None
    enable_desktop_notification: Optional[bool] = None
    enable_email: Optional[bool] = None

    # 提醒设置
    study_duration_reminder: Optional[int] = Field(None, ge=5, le=120)
    break_reminder: Optional[int] = Field(None, ge=5, le=60)
    posture_reminder: Optional[bool] = None

    # 显示偏好
    theme: Optional[str] = None
    language: Optional[str] = None
    timezone: Optional[str] = None

    # 扩展设置
    extra_settings: Optional[Dict[str, Any]] = None


class SettingsResponse(SettingsBase):
    """设置响应模式"""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MonthlyGoalUpdate(BaseModel):
    """月度目标更新模式"""
    year: int = Field(..., description="年份")
    month: int = Field(..., ge=1, le=12, description="月份")
    target_hours: Optional[int] = Field(None, ge=1, le=300, description="学习时长目标（小时）")
    target_days: Optional[int] = Field(None, ge=1, le=31, description="学习天数目标")
    target_focus_score: Optional[float] = Field(None, ge=0, le=100, description="目标专注分数")


class MonthlyGoalResponse(BaseModel):
    """月度目标响应模式"""
    year: int
    month: int
    target_hours: int
    target_days: int
    target_focus_score: Optional[float] = None
    current_hours: float = 0
    current_days: int = 0
    current_focus_score: float = 0
    progress_hours: float = 0
    progress_days: float = 0
