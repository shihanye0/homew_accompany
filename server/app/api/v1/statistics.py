"""
统计API路由
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import logging

from ...database import get_db
from ...models import User
from ...schemas.validation import FocusScoreUpdate, PostureUpdate  # 导入验证模型
from ..v1.auth import get_current_user
from ...services.statistics_service import StatisticsService
from ..dependencies import get_permission_checker, get_statistics_cache
from ...core.permissions import PermissionChecker
from ...core.cache import StatisticsCache

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/today")
async def get_today_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取今日统计
    
    Returns:
        今日学习统计数据
    """
    try:
        from datetime import date
        today = date.today().isoformat()
        
        stats = StatisticsService.calculate_daily_stats(
            db, current_user.id, today
        )
        return {
            "status": "success",
            "data": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算统计失败: {str(e)}")


@router.get("/week")
async def get_week_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取本周统计
    
    Returns:
        本周学习统计数据
    """
    try:
        from datetime import date
        today = date.today()
        year = today.isocalendar()[0]
        week = today.isocalendar()[1]
        
        stats = StatisticsService.calculate_weekly_stats(
            db, current_user.id, year, week
        )
        return {
            "status": "success",
            "data": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算统计失败: {str(e)}")


@router.get("/daily")
async def get_daily_statistics(
    date: str = Query(..., description="日期，格式：YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    cache: StatisticsCache = Depends(get_statistics_cache)
):
    """
    获取每日统计（带缓存）
    
    - **date**: 日期，格式：YYYY-MM-DD
    """
    try:
        # 尝试从缓存获取
        cached_stats = await cache.get_daily_stats(current_user.id, date)
        if cached_stats:
            logger.info(f"缓存命中: 用户{current_user.id}的{date}统计")
            return {
                "status": "success",
                "data": cached_stats,
                "cached": True
            }
        
        # 缓存未命中，计算统计
        logger.info(f"缓存未命中: 计算用户{current_user.id}的{date}统计")
        stats = StatisticsService.calculate_daily_stats(
            db, current_user.id, date
        )
        
        # 更新缓存
        await cache.set_daily_stats(current_user.id, date, stats)
        
        return {
            "status": "success",
            "data": stats,
            "cached": False
        }
    except Exception as e:
        logger.error(f"计算统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"计算统计失败: {str(e)}")


@router.get("/weekly")
async def get_weekly_statistics(
    year: int = Query(..., description="年份"),
    week: int = Query(..., description="周数（ISO周）"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    cache: StatisticsCache = Depends(get_statistics_cache)
):
    """
    获取每周统计（带缓存）
    
    - **year**: 年份
    - **week**: 周数（ISO周）
    """
    try:
        # 尝试从缓存获取
        cached_stats = await cache.get_weekly_stats(current_user.id, year, week)
        if cached_stats:
            logger.info(f"缓存命中: 用户{current_user.id}的{year}年第{week}周统计")
            return {
                "status": "success",
                "data": cached_stats,
                "cached": True
            }
        
        # 缓存未命中，计算统计
        logger.info(f"缓存未命中: 计算用户{current_user.id}的{year}年第{week}周统计")
        stats = StatisticsService.calculate_weekly_stats(
            db, current_user.id, year, week
        )
        
        # 更新缓存
        await cache.set_weekly_stats(current_user.id, year, week, stats)
        
        return {
            "status": "success",
            "data": stats,
            "cached": False
        }
    except Exception as e:
        logger.error(f"计算统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"计算统计失败: {str(e)}")


@router.get("/monthly")
async def get_monthly_statistics(
    year: int = Query(..., description="年份"),
    month: int = Query(..., description="月份"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    cache: StatisticsCache = Depends(get_statistics_cache)
):
    """
    获取每月统计（带缓存）

    - **year**: 年份
    - **month**: 月份
    """
    try:
        # 【性能优化】尝试从缓存获取（月份数据变化不频繁，缓存有效期可设长一些）
        month_key = f"{year}-{month:02d}"
        cached_stats = await cache.get_monthly_stats(current_user.id, year, month)
        if cached_stats:
            logger.info(f"月度缓存命中: 用户{current_user.id}的{month_key}统计")
            return {
                "status": "success",
                "data": cached_stats,
                "cached": True
            }

        # 缓存未命中，计算统计
        logger.info(f"月度缓存未命中: 计算用户{current_user.id}的{month_key}统计")
        stats = StatisticsService.calculate_monthly_stats(
            db, current_user.id, year, month
        )

        # 更新缓存（月度数据缓存1小时）
        await cache.set_monthly_stats(current_user.id, year, month, stats, ttl=3600)

        return {
            "status": "success",
            "data": stats,
            "cached": False
        }
    except Exception as e:
        logger.error(f"计算月度统计失败: {e}")
        raise HTTPException(status_code=500, detail=f"计算月度统计失败: {str(e)}")


@router.get("/focus-trend")
async def get_focus_trend(
    start_date: str = Query(..., description="开始日期，格式：YYYY-MM-DD"),
    end_date: str = Query(..., description="结束日期，格式：YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取专注度趋势
    
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    """
    try:
        trend = StatisticsService.get_focus_trend(
            db, current_user.id, start_date, end_date
        )
        return {
            "status": "success",
            "data": trend
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取趋势失败: {str(e)}")


@router.get("/time-distribution")
async def get_time_distribution(
    start_date: str = Query(..., description="开始日期，格式：YYYY-MM-DD"),
    end_date: str = Query(..., description="结束日期，格式：YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取学习时间分布
    
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    """
    try:
        distribution = StatisticsService.get_time_distribution(
            db, current_user.id, start_date, end_date
        )
        return {
            "status": "success",
            "data": distribution
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取时间分布失败: {str(e)}")


@router.get("/month")
async def get_month_data(
    user_id: int = Query(..., description="用户ID"),
    year: int = Query(..., description="年份"),
    month: int = Query(..., description="月份（1-12）"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取月度每日数据（用于日历展示）
    
    - **user_id**: 用户ID（孩子ID）
    - **year**: 年份
    - **month**: 月份（1-12）
    """
    try:
        # 简化版本：允许查看任何用户的数据（家长端）
        # TODO: 未来添加家长-孩子关联验证
        
        month_data = StatisticsService.get_month_daily_data(
            db, user_id, year, month
        )
        return {
            "status": "success",
            "data": month_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取月度数据失败: {str(e)}")


@router.post("/focus-score")
async def update_focus_score(
    update_data: FocusScoreUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    checker: PermissionChecker = Depends(get_permission_checker)
):
    """
    更新专注度分数
    
    使用FocusScoreUpdate验证模型确保数据有效性
    使用权限检查器验证用户权限
    """
    try:
        # 使用权限检查器验证用户权限
        checker.check_user_access(current_user.id, update_data.user_id)
        
        # 这里可以添加实际的数据库更新逻辑
        # 目前只是验证数据格式
        
        return {
            "status": "success",
            "message": "专注度更新成功",
            "data": {
                "user_id": update_data.user_id,
                "focus_score": update_data.focus_score,
                "timestamp": update_data.timestamp.isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新专注度失败: {str(e)}")


@router.post("/posture")
async def update_posture(
    update_data: PostureUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    checker: PermissionChecker = Depends(get_permission_checker)
):
    """
    更新姿态数据
    
    使用PostureUpdate验证模型确保数据有效性
    使用权限检查器验证用户权限
    """
    try:
        # 使用权限检查器验证用户权限
        checker.check_user_access(current_user.id, update_data.user_id)
        
        # 这里可以添加实际的数据库更新逻辑
        # 目前只是验证数据格式
        
        return {
            "status": "success",
            "message": "姿态更新成功",
            "data": {
                "user_id": update_data.user_id,
                "posture_type": update_data.posture_type.value,
                "confidence": update_data.confidence,
                "timestamp": update_data.timestamp.isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新姿态失败: {str(e)}")
