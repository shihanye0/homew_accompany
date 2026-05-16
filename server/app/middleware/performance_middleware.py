"""
性能监控中间件

记录每个API请求的响应时间和状态码
使用采样减少性能开销
"""

import time
import random
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from ..core.performance_monitor import performance_monitor


class PerformanceMiddleware(BaseHTTPMiddleware):
    """性能监控中间件"""
    
    def __init__(self, app, sample_rate: float = 0.1):
        """
        初始化性能监控中间件
        
        Args:
            app: FastAPI应用
            sample_rate: 采样率(0.0-1.0),默认0.1表示只记录10%的请求
        """
        super().__init__(app)
        self.sample_rate = sample_rate
    
    async def dispatch(self, request: Request, call_next):
        """
        处理请求并记录性能指标
        
        Args:
            request: FastAPI请求对象
            call_next: 下一个中间件或路由处理器
            
        Returns:
            响应对象
        """
        # 决定是否采样此请求
        should_sample = random.random() < self.sample_rate
        
        # 记录开始时间
        start_time = time.time()
        
        # 处理请求
        response = await call_next(request)
        
        # 计算耗时
        duration = time.time() - start_time
        
        # 只在采样时记录性能数据
        if should_sample:
            # 构建端点标识
            endpoint = f"{request.method} {request.url.path}"
            
            # 记录性能数据
            performance_monitor.record_request(endpoint, duration, response.status_code)
        
        # 添加响应头(总是添加,方便调试)
        response.headers["X-Response-Time"] = f"{duration:.3f}s"
        
        return response
