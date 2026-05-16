"""
用户管理API
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload
from typing import List

from ...database import get_db
from ...models.user import User
from ...schemas.user import UserResponse, UserUpdate
from .auth import get_current_active_user
from ..dependencies import (
    require_self_or_parent,
    get_permission_checker,
    get_user_cache
)
from ...core.permissions import PermissionChecker
from ...core.cache import UserCache
import logging
import time

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取用户列表（需要管理员权限）
    
    使用Eager Loading预加载关联数据,避免N+1查询问题
    
    Args:
        skip: 跳过的记录数
        limit: 返回的最大记录数
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        List[UserResponse]: 用户列表
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 使用selectinload预加载关联数据,避免N+1查询
    start_time = time.time()
    users = db.query(User).options(
        selectinload(User.sessions),
        selectinload(User.children)
    ).offset(skip).limit(limit).all()
    query_time = time.time() - start_time
    
    logger.info(f"查询用户列表: {len(users)}条记录, 耗时: {query_time:.3f}s")
    
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    checker: PermissionChecker = Depends(get_permission_checker),
    cache: UserCache = Depends(get_user_cache)
):
    """
    获取指定用户信息
    
    使用权限检查器验证访问权限:
    - 本人可以访问自己的信息
    - 家长可以访问孩子的信息
    - 管理员可以访问所有用户信息
    
    使用缓存提升性能
    使用Eager Loading预加载关联数据
    
    Args:
        user_id: 用户ID
        db: 数据库会话
        current_user: 当前用户
        checker: 权限检查器
        cache: 用户缓存
        
    Returns:
        UserResponse: 用户信息
    """
    # 管理员可以访问所有用户
    if not current_user.is_superuser:
        # 使用权限检查器验证访问权限(本人或家长)
        checker.check_self_or_parent(current_user.id, user_id)
    
    # 尝试从缓存获取
    cached_user = await cache.get_user(user_id)
    if cached_user:
        logger.debug(f"缓存命中: user:{user_id}")
        return cached_user
    
    # 缓存未命中,查询数据库
    logger.debug(f"缓存未命中: user:{user_id}")
    start_time = time.time()
    
    # 使用joinedload预加载会话数据,避免N+1查询
    user = db.query(User).options(
        joinedload(User.sessions),
        selectinload(User.children)
    ).filter(User.id == user_id).first()
    
    query_time = time.time() - start_time
    logger.info(f"查询用户: user:{user_id}, 耗时: {query_time:.3f}s")
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 更新缓存
    user_dict = {
        "id": user.id,
        "username": user.username,
        "nickname": user.nickname,
        "phone": user.phone,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }
    await cache.set_user(user_id, user_dict)
    
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    checker: PermissionChecker = Depends(get_permission_checker),
    cache: UserCache = Depends(get_user_cache)
):
    """
    更新用户信息
    
    使用权限检查器验证访问权限:
    - 本人可以更新自己的信息
    - 家长可以更新孩子的信息
    - 管理员可以更新所有用户信息
    
    更新后立即更新缓存
    
    Args:
        user_id: 用户ID
        user_update: 更新的用户信息
        db: 数据库会话
        current_user: 当前用户
        checker: 权限检查器
        cache: 用户缓存
        
    Returns:
        UserResponse: 更新后的用户信息
    """
    # 管理员可以更新所有用户
    if not current_user.is_superuser:
        # 使用权限检查器验证访问权限(本人或家长)
        checker.check_self_or_parent(current_user.id, user_id)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 更新字段
    if user_update.nickname is not None:
        user.nickname = user_update.nickname
    if user_update.phone is not None:
        user.phone = user_update.phone
    if user_update.password is not None:
        from ...core.security import get_password_hash
        user.hashed_password = get_password_hash(user_update.password)
    
    db.commit()
    db.refresh(user)
    
    # 立即更新缓存
    user_dict = {
        "id": user.id,
        "username": user.username,
        "nickname": user.nickname,
        "phone": user.phone,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None
    }
    await cache.set_user(user_id, user_dict)
    logger.info(f"用户缓存已更新: user:{user_id}")
    
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除用户（需要管理员权限）
    
    Args:
        user_id: 用户ID
        db: 数据库会话
        current_user: 当前用户
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    db.delete(user)
    db.commit()
