"""
错误处理测试
测试服务器端错误处理器和中间件
"""

import pytest
import asyncio
from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from pydantic import ValidationError
from app.core.error_handler import ErrorHandler


class MockRequest:
    """模拟Request对象"""
    def __init__(self, path: str = "/test", method: str = "GET"):
        self.url = type('obj', (object,), {'path': path})()
        self.method = method


def test_handle_database_error_integrity():
    """测试处理完整性约束错误"""
    request = MockRequest()
    exc = IntegrityError("statement", "params", "orig")
    
    # 使用asyncio.run运行异步函数
    response = asyncio.run(ErrorHandler.handle_database_error(request, exc))
    
    assert isinstance(response, JSONResponse)
    assert response.status_code == status.HTTP_409_CONFLICT
    assert "数据冲突" in response.body.decode()


def test_handle_database_error_generic():
    """测试处理通用数据库错误"""
    request = MockRequest()
    exc = SQLAlchemyError("database error")
    
    response = asyncio.run(ErrorHandler.handle_database_error(request, exc))
    
    assert isinstance(response, JSONResponse)
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "数据库操作失败" in response.body.decode()


def test_handle_validation_error():
    """测试处理验证错误"""
    from pydantic import BaseModel, Field
    
    class TestModel(BaseModel):
        value: int = Field(..., gt=0)
    
    request = MockRequest()
    
    try:
        TestModel(value=-1)
    except ValidationError as exc:
        response = asyncio.run(ErrorHandler.handle_validation_error(request, exc))
        
        assert isinstance(response, JSONResponse)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        assert "验证失败" in response.body.decode()


def test_handle_generic_error():
    """测试处理通用错误"""
    request = MockRequest()
    exc = Exception("unexpected error")
    
    response = asyncio.run(ErrorHandler.handle_generic_error(request, exc))
    
    assert isinstance(response, JSONResponse)
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "服务器内部错误" in response.body.decode()


def test_format_error_response():
    """测试格式化错误响应"""
    response = ErrorHandler.format_error_response(
        detail="测试错误",
        error_type="test_error",
        status_code=status.HTTP_400_BAD_REQUEST,
        extra={"field": "value"}
    )
    
    assert isinstance(response, JSONResponse)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    body = response.body.decode()
    assert "测试错误" in body
    assert "test_error" in body
    assert "field" in body


def test_format_error_response_without_extra():
    """测试格式化错误响应(无额外信息)"""
    response = ErrorHandler.format_error_response(
        detail="简单错误",
        error_type="simple_error"
    )
    
    assert isinstance(response, JSONResponse)
    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    
    body = response.body.decode()
    assert "简单错误" in body
    assert "simple_error" in body


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
