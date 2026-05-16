"""
权限检查器

提供统一的权限验证功能,确保用户只能访问授权的数据
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional


class PermissionChecker:
    """权限检查器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_user_access(self, current_user_id: int, target_user_id: int) -> bool:
        """
        检查用户是否可以访问目标用户数据
        
        Args:
            current_user_id: 当前登录用户ID
            target_user_id: 目标用户ID
            
        Returns:
            True if access is allowed
            
        Raises:
            HTTPException: 403 if access is denied
        """
        if current_user_id == target_user_id:
            return True
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问其他用户的数据"
        )
    
    def check_parent_access(self, parent_id: int, child_id: int) -> bool:
        """
        检查家长是否可以访问孩子数据
        
        Args:
            parent_id: 家长用户ID
            child_id: 孩子用户ID
            
        Returns:
            True if access is allowed
            
        Raises:
            HTTPException: 403 if access is denied
        """
        from ..models.parent_child import ParentChild
        
        binding = self.db.query(ParentChild).filter(
            ParentChild.parent_id == parent_id,
            ParentChild.child_id == child_id
        ).first()
        
        if binding:
            return True
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该孩子的数据"
        )
    
    def check_message_access(self, user_id: int, message_id: int) -> bool:
        """
        检查用户是否可以访问消息
        
        Args:
            user_id: 用户ID
            message_id: 消息ID
            
        Returns:
            True if access is allowed
            
        Raises:
            HTTPException: 403 if access is denied, 404 if message not found
        """
        from ..models.message import Message
        
        message = self.db.query(Message).filter(
            Message.id == message_id
        ).first()
        
        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="消息不存在"
            )
        
        if message.from_user_id == user_id or message.to_user_id == user_id:
            return True
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该消息"
        )
    
    def check_self_or_parent(self, current_user_id: int, target_user_id: int) -> bool:
        """
        检查是否是本人或家长
        
        Args:
            current_user_id: 当前登录用户ID
            target_user_id: 目标用户ID
            
        Returns:
            True if access is allowed
            
        Raises:
            HTTPException: 403 if access is denied
        """
        # 先检查是否是本人
        if current_user_id == target_user_id:
            return True
        
        # 检查是否是家长
        try:
            return self.check_parent_access(current_user_id, target_user_id)
        except HTTPException:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问该用户的数据"
            )
