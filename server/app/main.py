"""
FastAPI主应用
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware  # 【性能优化】添加GZip压缩
from datetime import datetime
import json
import asyncio
import logging

from .config import settings
from .database import init_db
from .api.v1 import api_router
from .middleware.error_middleware import ErrorHandlingMiddleware
from .middleware.performance_middleware import PerformanceMiddleware
from .core.logging_config import setup_logging

logger = logging.getLogger(__name__)


# 自定义JSON编码器，确保datetime序列化为UTC格式（带Z后缀）
class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            # 确保datetime序列化为UTC格式，带Z后缀
            return obj.strftime('%Y-%m-%dT%H:%M:%SZ')
        return super().default(obj)


# 初始化日志系统
setup_logging(log_level="INFO")

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="作业陪伴系统后端API",
    debug=settings.DEBUG
)

# 【性能优化】添加GZip压缩中间件 - 压缩响应体，减少带宽
# minimum_size=1000 表示只压缩大于1000字节的响应
app.add_middleware(GZipMiddleware, minimum_size=1000)

# 添加错误处理中间件(必须在其他中间件之前)
app.add_middleware(ErrorHandlingMiddleware)

# 添加性能监控中间件(采样率10%以减少开销)
app.add_middleware(PerformanceMiddleware, sample_rate=0.1)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册API路由
app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    from .api.v1.websocket import connection_manager

    print(f"[启动] {settings.APP_NAME} v{settings.APP_VERSION} 正在启动...")
    # 初始化数据库
    init_db()
    print("[完成] 数据库初始化完成")

    # 启动 WebSocket 连接健康检查后台任务
    async def ws_health_check_loop():
        while True:
            await asyncio.sleep(60)
            try:
                await connection_manager.cleanup_stale_connections()
            except Exception as e:
                logger.error(f"[WS] 健康检查失败: {e}")

    app.state.ws_health_task = asyncio.create_task(ws_health_check_loop())
    print("[完成] WebSocket 健康检查任务已启动")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    print(f"[关闭] {settings.APP_NAME} 正在关闭...")
    # 停止 WebSocket 健康检查任务
    if hasattr(app.state, 'ws_health_task'):
        app.state.ws_health_task.cancel()
        print("[完成] WebSocket 健康检查任务已停止")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用{settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
