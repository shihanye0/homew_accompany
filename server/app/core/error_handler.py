"""
统一错误处理器
处理各种类型的异常并返回标准化的错误响应
"""

import logging
import traceback
from typing import Optional, Dict, Any
from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from pydantic import ValidationError

logger = logging.getLogger(__name__)


class ErrorHandler:
    """统一错误处理器"""
    
    @staticmethod
    async def handle_database_error(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        """
        处理数据库错误
        
        Args:
            request: FastAPI请求对象
            exc: SQLAlchemy异常
            
        Returns:
            JSON错误响应
        """
        logger.error(f"数据库错误: {str(exc)}", extra={
            "path": request.url.path,
            "method": request.method,
            "traceback": traceback.format_exc()
        })
        
        # 处理完整性约束错误
        if isinstance(exc, IntegrityError):
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content={
                    "detail": "数据冲突,请检查输入",
                    "error_type": "integrity_error"
                }
            )
        
        # 通用数据库错误
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "数据库操作失败",
                "error_type": "database_error"
            }
        )
    
    @staticmethod
    async def handle_validation_error(request: Request, exc: ValidationError) -> JSONResponse:
        """
        处理Pydantic验证错误
        
        Args:
            request: FastAPI请求对象
            exc: Pydantic验证异常
            
        Returns:
            JSON错误响应
        """
        logger.warning(f"验证错误: {exc.errors()}", extra={
            "path": request.url.path,
            "method": request.method
        })
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "detail": "输入验证失败",
                "error_type": "validation_error",
                "errors": exc.errors()
            }
        )
    
    @staticmethod
    async def handle_generic_error(request: Request, exc: Exception) -> JSONResponse:
        """
        处理通用未捕获错误
        
        Args:
            request: FastAPI请求对象
            exc: 通用异常
            
        Returns:
            JSON错误响应
        """
        logger.error(f"未处理的错误: {str(exc)}", extra={
            "path": request.url.path,
            "method": request.method,
            "exception_type": type(exc).__name__,
            "traceback": traceback.format_exc()
        })
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "服务器内部错误",
                "error_type": "internal_error"
            }
        )
    
    @staticmethod
    def format_error_response(
        detail: str,
        error_type: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        extra: Optional[Dict[str, Any]] = None
    ) -> JSONResponse:
        """
        格式化错误响应
        
        Args:
            detail: 错误详情
            error_type: 错误类型
            status_code: HTTP状态码
            extra: 额外信息
            
        Returns:
            JSON错误响应
        """
        content = {
            "detail": detail,
            "error_type": error_type
        }
        
        if extra:
            content.update(extra)
        
        return JSONResponse(
            status_code=status_code,
            content=content
        )
