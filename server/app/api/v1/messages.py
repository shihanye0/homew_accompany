"""
消息API路由
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
import logging

from ...database import get_db
from ...models.user import User
from ...models.message import Message
from ...schemas.base import BaseSchema
from ...schemas.validation import MessageCreate
from .auth import get_current_active_user
from ..dependencies import get_permission_checker
from ...core.permissions import PermissionChecker
from .websocket import connection_manager

router = APIRouter()
logger = logging.getLogger(__name__)


# Pydantic 模型
class MessageResponse(BaseSchema):
    """消息响应模型"""
    id: int
    from_user_id: int
    to_user_id: int
    message_type: str
    content: str
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime]


class MarkReadRequest(BaseModel):
    """标记已读请求模型"""
    message_ids: List[int]


class MarkSingleReadRequest(BaseModel):
    """标记单条消息已读请求模型"""
    pass  # 消息ID从路径参数获取


@router.post("/", response_model=MessageResponse)
async def create_message(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    checker: PermissionChecker = Depends(get_permission_checker)
):
    """
    创建新消息
    
    使用MessageCreate验证模型确保数据有效性
    使用权限检查器验证发送者权限
    通过SSE推送新消息通知给接收者
    """
    try:
        # 使用权限检查器验证发送者是当前用户
        checker.check_user_access(current_user.id, message_data.from_user_id)
        
        # 验证接收者存在
        to_user = db.query(User).filter(User.id == message_data.to_user_id).first()
        if not to_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="接收者不存在"
            )
        
        # 创建消息
        message = Message(
            from_user_id=message_data.from_user_id,
            to_user_id=message_data.to_user_id,
            content=message_data.content,
            message_type=message_data.message_type.value,
            is_read=False,
            created_at=datetime.utcnow()
        )
        
        db.add(message)
        db.commit()
        db.refresh(message)
        
        logger.info(f"[Messages] 用户 {current_user.id} 发送消息给用户 {message_data.to_user_id}")

        # 通过 WebSocket 推送新消息通知给接收者（替代 SSE）
        await connection_manager.send_message(
            message_data.to_user_id,
            {
                "type": "new_message",
                "data": {
                    "id": message.id,
                    "from_user_id": message.from_user_id,
                    "from_nickname": current_user.nickname,
                    "content": message.content,
                    "message_type": message.message_type,
                    "created_at": message.created_at.isoformat()
                }
            },
            connection_type="child"
        )
        
        return message
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"[Messages] 创建消息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建消息失败"
        )


@router.get("/unread", response_model=List[MessageResponse])
async def get_unread_messages(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户的未读消息列表
    
    返回所有未读消息（is_read=False），按创建时间升序排列（最早的在前）
    """
    try:
        messages = db.query(Message).filter(
            and_(
                Message.to_user_id == current_user.id,
                Message.is_read == False
            )
        ).order_by(Message.created_at.asc()).all()
        
        logger.info(f"[Messages] 获取用户 {current_user.id} 的未读消息: {len(messages)} 条")
        return messages
        
    except Exception as e:
        logger.error(f"[Messages] 获取未读消息失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取未读消息失败"
        )


@router.post("/mark-read")
async def mark_messages_as_read(
    request: MarkReadRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    批量标记消息为已读
    
    将指定的消息ID列表标记为已读，设置is_read=True, read_at=当前时间
    只能标记发送给当前用户的消息
    """
    try:
        # 验证所有消息都属于当前用户
        messages = db.query(Message).filter(
            and_(
                Message.id.in_(request.message_ids),
                Message.to_user_id == current_user.id
            )
        ).all()
        
        if len(messages) != len(request.message_ids):
            logger.warning(f"[Messages] 用户 {current_user.id} 尝试标记不属于自己的消息")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权标记这些消息"
            )
        
        # 标记为已读
        now = datetime.utcnow()
        for msg in messages:
            msg.is_read = True
            msg.read_at = now
        
        db.commit()
        
        logger.info(f"[Messages] 用户 {current_user.id} 标记了 {len(messages)} 条消息为已读")
        return {
            "success": True,
            "marked_count": len(messages)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"[Messages] 标记消息为已读失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="标记消息失败"
        )


@router.post("/{message_id}/mark-read")
async def mark_single_message_as_read(
    message_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    标记单条消息为已读

    将指定的消息标记为已读，设置is_read=True, read_at=当前时间
    只能标记发送给当前用户的消息
    通过WebSocket推送状态更新给发送者
    """
    try:
        # 查找消息
        message = db.query(Message).filter(
            and_(
                Message.id == message_id,
                Message.to_user_id == current_user.id
            )
        ).first()
        
        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="消息不存在或无权访问"
            )
        
        # 如果已经是已读状态，直接返回
        if message.is_read:
            return {
                "success": True,
                "message": "消息已经是已读状态"
            }
        
        # 标记为已读
        message.is_read = True
        message.read_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"[Messages] 用户 {current_user.id} 标记消息 {message_id} 为已读")

        # 通过 WebSocket 推送已读状态给发送者（替代 SSE）
        await connection_manager.send_message(
            message.from_user_id,
            {
                "type": "message_status",
                "data": {
                    "message_id": message_id,
                    "is_read": True,
                    "read_at": message.read_at.isoformat()
                }
            },
            connection_type="parent"
        )
        
        return {
            "success": True,
            "message": "标记成功"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"[Messages] 标记消息为已读失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="标记消息失败"
        )


# SSE stream 端点已废弃，消息推送统一使用 WebSocket
