"""
错误处理中间件
捕获所有未处理的异常并返回标准化的错误响应
"""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.exc import SQLAlchemyError
from pydantic import ValidationError
from ..core.error_handler import ErrorHandler


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """错误处理中间件"""
    
    async def dispatch(self, request: Request, call_next):
        """
        处理请求并捕获异常
        
        Args:
            request: FastAPI请求对象
            call_next: 下一个中间件或路由处理器
            
        Returns:
            响应对象或错误响应
        """
        try:
            response = await call_next(request)
            return response
        except SQLAlchemyError as exc:
            # 数据库错误
            return await ErrorHandler.handle_database_error(request, exc)
        except ValidationError as exc:
            # 验证错误
            return await ErrorHandler.handle_validation_error(request, exc)
        except Exception as exc:
            # 通用错误
            return await ErrorHandler.handle_generic_error(request, exc)
