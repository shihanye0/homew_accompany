"""
设置管理API
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from ...database import get_db
from ...models.user import User
from ...models.settings import UserSettings
from ...models.session import StudySession
from ...models.statistics import DailyStatistics
from ...models.parent_child import ParentChild
from ...schemas.settings import (
    SettingsResponse, SettingsUpdate, SettingsCreate,
    MonthlyGoalUpdate, MonthlyGoalResponse
)
from .auth import get_current_active_user
from ..dependencies import get_permission_checker
from ...core.permissions import PermissionChecker
from ...utils.timezone import get_beijing_time

router = APIRouter()


def get_or_create_settings(db: Session, user_id: int) -> UserSettings:
    """获取或创建用户设置"""
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == user_id
    ).first()

    if not settings:
        settings = UserSettings(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return settings


def get_monthly_goal_from_settings(settings: UserSettings, year: int, month: int) -> Optional[dict]:
    """从设置中获取月度目标"""
    extra = settings.get_extra_settings()
    monthly_goal = extra.get("monthly_goal", {})

    if monthly_goal.get("year") == year and monthly_goal.get("month") == month:
        return monthly_goal

    return None


def set_monthly_goal_to_settings(settings: UserSettings, year: int, month: int, goal: dict):
    """设置月度目标到设置中"""
    extra = settings.get_extra_settings()
    extra["monthly_goal"] = {
        "year": year,
        "month": month,
        "target_hours": goal.get("target_hours", 60),
        "target_days": goal.get("target_days", 20),
        "target_focus_score": goal.get("target_focus_score")
    }
    settings.set_extra_settings(extra)


@router.get("/monthly-goal/{child_id}", response_model=MonthlyGoalResponse)
async def get_monthly_goal(
    child_id: int,
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    checker: PermissionChecker = Depends(get_permission_checker)
):
    """
    获取孩子的月度目标

    Args:
        child_id: 孩子用户ID
        year: 年份
        month: 月份 (1-12)
    """
    # 验证权限（家长或本人）
    checker.check_self_or_parent(current_user.id, child_id)

    # 获取设置
    settings = get_or_create_settings(db, child_id)

    # 获取月度目标
    goal = get_monthly_goal_from_settings(settings, year, month)

    # 计算当月实际数据（北京时间）
    beijing_tz = get_beijing_time()
    start_date = beijing_tz.replace(year=year, month=month, day=1, hour=0, minute=0, second=0)
    if month == 12:
        end_date = start_date.replace(year=year + 1, month=1)
    else:
        end_date = start_date.replace(month=month + 1)

    # 查询当月统计数据（使用 .date() 转换为 date 对象进行比较）
    daily_stats = db.query(DailyStatistics).filter(
        DailyStatistics.user_id == child_id,
        DailyStatistics.date >= start_date.date(),
        DailyStatistics.date < end_date.date()
    ).all()

    # 计算实际值
    current_hours = sum(s.total_duration for s in daily_stats) / 3600
    current_days = len(daily_stats)
    current_focus = sum(s.avg_focus_score * s.total_duration for s in daily_stats) / max(sum(s.total_duration for s in daily_stats), 1)

    # 默认目标
    target_hours = goal.get("target_hours", 60) if goal else 60
    target_days = goal.get("target_days", 20) if goal else 20

    return MonthlyGoalResponse(
        year=year,
        month=month,
        target_hours=target_hours,
        target_days=target_days,
        target_focus_score=goal.get("target_focus_score") if goal else None,
        current_hours=round(current_hours, 1),
        current_days=current_days,
        current_focus_score=round(current_focus, 1),
        progress_hours=round(min(current_hours / target_hours * 100, 100), 1) if target_hours > 0 else 0,
        progress_days=round(min(current_days / target_days * 100, 100), 1) if target_days > 0 else 0
    )


@router.put("/monthly-goal/{child_id}", response_model=MonthlyGoalResponse)
async def set_monthly_goal(
    child_id: int,
    goal_update: MonthlyGoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    checker: PermissionChecker = Depends(get_permission_checker)
):
    """
    设置孩子的月度目标

    Args:
        child_id: 孩子用户ID
        goal_update: 月度目标更新数据
    """
    # 验证权限（家长或本人）
    checker.check_self_or_parent(current_user.id, child_id)

    # 获取设置
    settings = get_or_create_settings(db, child_id)

    # 构建目标数据
    goal_data = {
        "target_hours": goal_update.target_hours if goal_update.target_hours is not None else 60,
        "target_days": goal_update.target_days if goal_update.target_days is not None else 20,
        "target_focus_score": goal_update.target_focus_score
    }

    # 保存到设置
    set_monthly_goal_to_settings(settings, goal_update.year, goal_update.month, goal_data)
    db.commit()

    # 返回更新后的目标（含实际进度）
    return await get_monthly_goal(child_id, goal_update.year, goal_update.month, db, current_user, checker)


@router.get("/", response_model=SettingsResponse)
async def get_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户的设置

    Args:
        db: 数据库会话
        current_user: 当前用户

    Returns:
        SettingsResponse: 用户设置
    """
    return get_or_create_settings(db, current_user.id)


@router.get("/{user_id}", response_model=SettingsResponse)
async def get_user_settings(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    checker: PermissionChecker = Depends(get_permission_checker)
):
    """
    获取指定用户的设置
    
    使用权限检查器验证访问权限:
    - 本人可以访问自己的设置
    - 家长可以访问孩子的设置
    
    Args:
        user_id: 用户ID
        db: 数据库会话
        current_user: 当前用户
        checker: 权限检查器
        
    Returns:
        SettingsResponse: 用户设置
    """
    # 使用权限检查器验证访问权限(本人或家长)
    checker.check_self_or_parent(current_user.id, user_id)
    
    # 查询用户设置
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == user_id
    ).first()
    
    # 如果不存在，创建默认设置
    if not settings:
        settings = UserSettings(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return settings


@router.put("/", response_model=SettingsResponse)
async def update_settings(
    settings_update: SettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新当前用户的设置
    
    Args:
        settings_update: 更新的设置信息
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        SettingsResponse: 更新后的设置
    """
    # 查询用户设置
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user.id
    ).first()
    
    # 如果不存在，创建新设置
    if not settings:
        settings = UserSettings(user_id=current_user.id)
        db.add(settings)
    
    # 更新字段（只更新提供的字段）
    update_data = settings_update.model_dump(exclude_unset=True)
    
    # 处理扩展设置
    if 'extra_settings' in update_data:
        extra = update_data.pop('extra_settings')
        if extra is not None:
            settings.set_extra_settings(extra)
    
    # 更新其他字段
    for field, value in update_data.items():
        setattr(settings, field, value)
    
    db.commit()
    db.refresh(settings)
    
    return settings


@router.post("/reset", response_model=SettingsResponse)
async def reset_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    重置当前用户的设置为默认值
    
    Args:
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        SettingsResponse: 重置后的设置
    """
    # 查询用户设置
    settings = db.query(UserSettings).filter(
        UserSettings.user_id == current_user.id
    ).first()
    
    if settings:
        # 删除现有设置
        db.delete(settings)
        db.commit()
    
    # 创建默认设置
    settings = UserSettings(user_id=current_user.id)
    db.add(settings)
    db.commit()
    db.refresh(settings)
    
    return settings
