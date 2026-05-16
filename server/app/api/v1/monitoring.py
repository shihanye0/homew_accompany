"""
性能监控API端点

提供性能统计和健康检查接口
"""

from fastapi import APIRouter, Query, Depends
from typing import Optional, Dict, Any
from ...core.performance_monitor import performance_monitor
from ...core.database_monitor import get_db_monitor, DatabaseMonitor

router = APIRouter(tags=["monitoring"])


@router.get("/performance", response_model=Dict[str, Any])
async def get_performance_statistics(
    endpoint: Optional[str] = Query(None, description="指定端点,None表示所有端点")
):
    """
    获取性能统计信息
    
    Args:
        endpoint: 指定端点,例如 "GET /api/v1/users"
        
    Returns:
        性能统计数据
    """
    stats = performance_monitor.get_statistics(endpoint)
    
    return {
        "success": True,
        "data": stats
    }


@router.get("/performance/slow", response_model=Dict[str, Any])
async def get_slow_requests(
    threshold: Optional[float] = Query(None, description="慢请求阈值(秒)")
):
    """
    获取慢请求列表
    
    Args:
        threshold: 慢请求阈值(秒),None使用默认值0.2s
        
    Returns:
        慢请求列表
    """
    slow_requests = performance_monitor.get_slow_requests(threshold)
    
    return {
        "success": True,
        "data": slow_requests,
        "threshold": threshold or performance_monitor.slow_request_threshold
    }


@router.get("/health", response_model=Dict[str, Any])
async def health_check():
    """
    健康检查
    
    Returns:
        系统健康状态
    """
    health = performance_monitor.check_health()
    
    return {
        "success": True,
        "data": health
    }


@router.post("/performance/reset", response_model=Dict[str, Any])
async def reset_performance_statistics():
    """
    重置性能统计
    
    Returns:
        操作结果
    """
    performance_monitor.reset_statistics()
    
    return {
        "success": True,
        "message": "性能统计已重置"
    }


@router.get("/database/stats", response_model=Dict[str, Any])
async def get_database_statistics(
    db_monitor: DatabaseMonitor = Depends(get_db_monitor)
):
    """
    获取数据库查询统计信息
    
    包括:
    - 总查询次数
    - 慢查询次数和比率
    - 平均查询时间
    - 最长查询时间
    - 按类型统计的查询次数
    
    Returns:
        数据库查询统计数据
    """
    stats = db_monitor.get_stats()
    
    return {
        "success": True,
        "data": stats
    }


@router.get("/database/slow", response_model=Dict[str, Any])
async def get_slow_queries(
    limit: int = Query(10, description="返回的最大数量"),
    db_monitor: DatabaseMonitor = Depends(get_db_monitor)
):
    """
    获取慢查询列表
    
    Args:
        limit: 返回的最大数量
        
    Returns:
        慢查询列表
    """
    slow_queries = db_monitor.get_slow_queries(limit)
    
    return {
        "success": True,
        "data": slow_queries,
        "count": len(slow_queries)
    }


@router.post("/database/reset", response_model=Dict[str, Any])
async def reset_database_statistics(
    db_monitor: DatabaseMonitor = Depends(get_db_monitor)
):
    """
    重置数据库监控统计
    
    Returns:
        操作结果
    """
    db_monitor.reset_stats()
    
    return {
        "success": True,
        "message": "数据库监控统计已重置"
    }
