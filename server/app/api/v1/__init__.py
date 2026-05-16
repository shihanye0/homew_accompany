"""
API v1 路由
"""

from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .websocket import router as websocket_router
from .sessions import router as sessions_router
from .statistics import router as statistics_router
from .parent import router as parent_router
from .messages import router as messages_router
from .settings import router as settings_router
from .monitoring import router as monitoring_router
from .detection import router as detection_router

api_router = APIRouter()

# 注册子路由
api_router.include_router(auth_router, prefix="/auth", tags=["认证"])
api_router.include_router(users_router, prefix="/users", tags=["用户"])
api_router.include_router(sessions_router, prefix="/sessions", tags=["学习会话"])
api_router.include_router(statistics_router, prefix="/statistics", tags=["统计分析"])
api_router.include_router(parent_router, prefix="/parent", tags=["家长端"])
api_router.include_router(messages_router, prefix="/messages", tags=["消息"])
api_router.include_router(settings_router, prefix="/settings", tags=["设置"])
api_router.include_router(monitoring_router, prefix="/monitoring", tags=["性能监控"])
api_router.include_router(detection_router, prefix="/detection", tags=["物品检测"])
api_router.include_router(websocket_router, tags=["WebSocket"])


@api_router.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "homework_accompany_api",
        "version": "0.7.0"
    }
