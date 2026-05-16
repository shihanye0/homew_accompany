"""
数据验证Schema

提供统一的输入验证模型,确保API接收的数据符合业务规则
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class MessageType(str, Enum):
    """消息类型枚举"""
    TEXT = "text"
    SYSTEM = "system"
    ALERT = "alert"


class PostureType(str, Enum):
    """姿态类型枚举"""
    NORMAL = "normal"
    HEAD_DOWN = "head_down"
    LAYING = "laying"
    LOOKING_AWAY = "looking_away"
    STANDING = "standing"


class MessageCreate(BaseModel):
    """消息创建验证模型"""
    from_user_id: int = Field(..., gt=0, description="发送者用户ID")
    to_user_id: int = Field(..., gt=0, description="接收者用户ID")
    content: str = Field(..., min_length=1, max_length=1000, description="消息内容")
    message_type: MessageType = Field(default=MessageType.TEXT, description="消息类型")
    
    @field_validator('content')
    @classmethod
    def content_not_empty(cls, v: str) -> str:
        """验证消息内容不为空"""
        if not v.strip():
            raise ValueError('消息内容不能为空')
        return v.strip()
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "from_user_id": 1,
                "to_user_id": 2,
                "content": "你好",
                "message_type": "text"
            }
        }
    }


class FocusScoreUpdate(BaseModel):
    """专注度更新验证模型"""
    user_id: int = Field(..., gt=0, description="用户ID")
    focus_score: float = Field(..., ge=0, le=100, description="专注度分数")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")
    session_id: Optional[int] = Field(None, gt=0, description="会话ID")
    
    @field_validator('focus_score')
    @classmethod
    def round_score(cls, v: float) -> float:
        """四舍五入到两位小数"""
        return round(v, 2)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "focus_score": 85.5,
                "session_id": 123
            }
        }
    }


class PostureUpdate(BaseModel):
    """姿态更新验证模型"""
    user_id: int = Field(..., gt=0, description="用户ID")
    posture_type: PostureType = Field(..., description="姿态类型")
    confidence: float = Field(..., ge=0, le=1, description="置信度")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")
    session_id: Optional[int] = Field(None, gt=0, description="会话ID")
    
    @field_validator('confidence')
    @classmethod
    def round_confidence(cls, v: float) -> float:
        """四舍五入到三位小数"""
        return round(v, 3)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "posture_type": "normal",
                "confidence": 0.95,
                "session_id": 123
            }
        }
    }


class SessionCreate(BaseModel):
    """会话创建验证模型"""
    user_id: int = Field(..., gt=0, description="用户ID")
    start_time: datetime = Field(..., description="开始时间")
    device_info: Optional[Dict[str, Any]] = Field(None, description="设备信息")
    local_session_id: Optional[str] = Field(None, max_length=100, description="本地会话ID")
    
    @field_validator('start_time')
    @classmethod
    def validate_start_time(cls, v: datetime) -> datetime:
        """验证开始时间不能是未来时间"""
        if v > datetime.utcnow():
            raise ValueError('开始时间不能是未来时间')
        return v
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": 1,
                "start_time": "2026-01-24T10:00:00",
                "device_info": {"os": "Windows", "version": "10"},
                "local_session_id": "session_123"
            }
        }
    }
