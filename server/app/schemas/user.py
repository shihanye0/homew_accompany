"""
用户相关的Pydantic模式
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """用户基础模式"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")


class UserCreate(UserBase):
    """用户创建模式"""
    password: str = Field(..., min_length=6, max_length=50, description="密码")


class UserUpdate(BaseModel):
    """用户更新模式"""
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    password: Optional[str] = Field(None, min_length=6, max_length=50, description="新密码")


class UserInDB(UserBase):
    """数据库中的用户模式"""
    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserResponse(UserBase):
    """用户响应模式"""
    id: int
    is_active: bool
    created_at: datetime
    is_online: Optional[bool] = False  # 在线状态（用于家长端查看孩子）
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Token响应模式"""
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserResponse] = None  # 用户信息（包含ID等）


class TokenData(BaseModel):
    """Token数据模式"""
    username: Optional[str] = None
