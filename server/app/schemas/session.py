"""
会话相关的Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class EndSessionRequest(BaseModel):
    """结束会话请求"""
    focus_score: float = Field(..., ge=0, le=100, description="最终专注度得分(0-100)")
    
    @validator('focus_score')
    def validate_focus_score(cls, v):
        """验证专注度得分范围"""
        if not 0 <= v <= 100:
            raise ValueError('专注度得分必须在0-100之间')
        return v


class CreateEventRequest(BaseModel):
    """创建行为事件请求"""
    event_type: str = Field(..., description="事件类型")
    severity: str = Field(..., description="严重程度")
    duration: int = Field(..., ge=0, description="持续时间(秒)")
    timestamp: str = Field(..., description="事件时间戳(ISO格式)")
    
    @validator('event_type')
    def validate_event_type(cls, v):
        """验证事件类型"""
        valid_types = [
            'head_down', 'looking_around', 'looking_away', 
            'leaving_seat', 'touching_face', 'phone_usage',
            'laying_on_desk', 'standing'
        ]
        if v not in valid_types:
            raise ValueError(f'事件类型必须是以下之一: {", ".join(valid_types)}')
        return v
    
    @validator('severity')
    def validate_severity(cls, v):
        """验证严重程度"""
        valid_severities = ['info', 'warning', 'critical']
        if v not in valid_severities:
            raise ValueError(f'严重程度必须是以下之一: {", ".join(valid_severities)}')
        return v
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        """验证时间戳格式"""
        try:
            datetime.fromisoformat(v)
        except ValueError:
            raise ValueError('时间戳必须是有效的ISO格式')
        return v


class SessionStatsResponse(BaseModel):
    """会话统计响应"""
    session_id: int = Field(..., description="会话ID")
    duration: int = Field(..., description="会话时长(秒)")
    focus_score: float = Field(..., description="专注度得分")
    start_time: str = Field(..., description="开始时间")
    end_time: Optional[str] = Field(None, description="结束时间")
    status: str = Field(..., description="会话状态")
    
    class Config:
        from_attributes = True


class EventResponse(BaseModel):
    """事件响应"""
    event_id: int = Field(..., description="事件ID")
    session_id: int = Field(..., description="会话ID")
    event_type: str = Field(..., description="事件类型")
    severity: str = Field(..., description="严重程度")
    timestamp: str = Field(..., description="事件时间戳")
    
    class Config:
        from_attributes = True
