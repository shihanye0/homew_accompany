"""
API依赖注入

提供通用的依赖注入函数,用于权限验证、数据库会话等
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..api.v1.auth import get_current_user
from ..core.permissions import PermissionChecker
from ..core.cache import (
    cache_manager,
    user_cache,
    statistics_cache,
    session_cache,
    CacheManager,
    UserCache,
    StatisticsCache,
    SessionCache
)
from ..models.user import User


def get_cache_manager() -> CacheManager:
    """获取缓存管理器"""
    return cache_manager


def get_user_cache() -> UserCache:
    """获取用户缓存"""
    return user_cache


def get_statistics_cache() -> StatisticsCache:
    """获取统计缓存"""
    return statistics_cache


def get_session_cache() -> SessionCache:
    """获取会话缓存"""
    return session_cache


def get_permission_checker(db: Session = Depends(get_db)) -> PermissionChecker:
    """
    获取权限检查器实例
    
    Args:
        db: 数据库会话
        
    Returns:
        PermissionChecker: 权限检查器实例
    """
    return PermissionChecker(db)


def require_self_or_parent(
    target_user_id: int,
    current_user: User = Depends(get_current_user),
    checker: PermissionChecker = Depends(get_permission_checker)
) -> bool:
    """
    要求是本人或家长才能访问
    
    这是一个依赖函数,用于保护需要本人或家长权限的API端点
    
    Args:
        target_user_id: 目标用户ID
        current_user: 当前登录用户
        checker: 权限检查器
        
    Returns:
        True if access is allowed
        
    Raises:
        HTTPException: 403 if access is denied
        
    Example:
        @router.get("/users/{user_id}/data")
        async def get_user_data(
            user_id: int,
            _: bool = Depends(lambda user_id=user_id: require_self_or_parent(user_id))
        ):
            # 只有本人或家长可以访问
            pass
    """
    return checker.check_self_or_parent(current_user.id, target_user_id)


def require_user_access(
    target_user_id: int,
    current_user: User = Depends(get_current_user),
    checker: PermissionChecker = Depends(get_permission_checker)
) -> bool:
    """
    要求是本人才能访问
    
    Args:
        target_user_id: 目标用户ID
        current_user: 当前登录用户
        checker: 权限检查器
        
    Returns:
        True if access is allowed
        
    Raises:
        HTTPException: 403 if access is denied
    """
    return checker.check_user_access(current_user.id, target_user_id)


def require_parent_access(
    child_id: int,
    current_user: User = Depends(get_current_user),
    checker: PermissionChecker = Depends(get_permission_checker)
) -> bool:
    """
    要求是家长才能访问孩子数据
    
    Args:
        child_id: 孩子用户ID
        current_user: 当前登录用户(家长)
        checker: 权限检查器
        
    Returns:
        True if access is allowed
        
    Raises:
        HTTPException: 403 if access is denied
    """
    return checker.check_parent_access(current_user.id, child_id)


def require_message_access(
    message_id: int,
    current_user: User = Depends(get_current_user),
    checker: PermissionChecker = Depends(get_permission_checker)
) -> bool:
    """
    要求有权限访问消息
    
    Args:
        message_id: 消息ID
        current_user: 当前登录用户
        checker: 权限检查器
        
    Returns:
        True if access is allowed
        
    Raises:
        HTTPException: 403 if access is denied, 404 if message not found
    """
    return checker.check_message_access(current_user.id, message_id)
