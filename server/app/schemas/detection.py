"""
物体检测相关的Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime


class DetectionUpload(BaseModel):
    """上传检测结果请求"""
    session_id: str = Field(..., description="本地会话ID")
    detected_objects: List[str] = Field(default_factory=list, description="检测到的物品列表")
    phone_duration: int = Field(default=0, ge=0, description="手机使用时长（秒）")
    focus_score: float = Field(default=100.0, ge=0, le=100, description="专注度评分")

    @validator('detected_objects')
    def validate_objects(cls, v):
        """验证物品类别"""
        valid_classes = {'pen', 'phone', 'ruler', 'eraser', 'water_bottle'}
        for obj in v:
            if obj not in valid_classes:
                raise ValueError(f'无效的物品类别: {obj}，必须是: {valid_classes}')
        return v

    @validator('focus_score')
    def validate_focus_score(cls, v):
        """验证专注度范围"""
        if not 0 <= v <= 100:
            raise ValueError('专注度评分必须在0-100之间')
        return v


class DetectionUploadBatch(BaseModel):
    """批量上传检测结果请求"""
    detections: List[DetectionUpload]


class DetectionResponse(BaseModel):
    """检测结果响应"""
    id: int = Field(..., description="记录ID")
    user_id: int = Field(..., description="用户ID")
    session_id: Optional[str] = Field(None, description="会话ID")
    detected_objects: List[str] = Field(..., description="检测到的物品列表")
    phone_duration: int = Field(..., description="手机使用时长（秒）")
    focus_score: float = Field(..., description="专注度评分")
    phone_detected: bool = Field(..., description="是否检测到手机")
    timestamp: str = Field(..., description="检测时间")
    created_at: str = Field(..., description="创建时间")

    class Config:
        from_attributes = True


class CurrentDetectionResponse(BaseModel):
    """当前检测状态响应"""
    child_id: int = Field(..., description="孩子用户ID")
    objects: List[str] = Field(default_factory=list, description="当前检测到的物品")
    phone_detected: bool = Field(default=False, description="是否检测到手机")
    phone_duration: int = Field(default=0, description="手机使用时长（秒）")
    focus_score: float = Field(default=100.0, description="专注度评分")
    last_update: str = Field(..., description="最后更新时间")


class DetectionHistoryItem(BaseModel):
    """检测历史记录项"""
    id: int
    detected_objects: List[str]
    phone_detected: bool
    phone_duration: int
    focus_score: float
    timestamp: str

    class Config:
        from_attributes = True


class DetectionStatsResponse(BaseModel):
    """物品使用统计响应"""
    child_id: int
    date: str
    total_detections: int
    object_counts: dict  # {"pen": 100, "phone": 5, ...}
    phone_total_duration: int  # 总手机使用时长（秒）
    average_focus_score: float
    alert_count: int  # 告警次数（检测到手机）
