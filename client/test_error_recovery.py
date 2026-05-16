"""
客户端错误恢复测试
"""

import pytest
import time
import sys
import os

# 添加client/src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.error_recovery import ErrorRecovery, retry, fallback


class TestErrorRecovery:
    """错误恢复测试类"""
    
    def test_retry_success_on_first_attempt(self):
        """测试第一次尝试就成功"""
        call_count = [0]
        
        @ErrorRecovery.retry_on_error(max_retries=3)
        def successful_function():
            call_count[0] += 1
            return "success"
        
        result = successful_function()
        assert result == "success"
        assert call_count[0] == 1
    
    def test_retry_success_after_failures(self):
        """测试重试后成功"""
        call_count = [0]
        
        @ErrorRecovery.retry_on_error(max_retries=3, delay=0.1)
        def eventually_successful():
            call_count[0] += 1
            if call_count[0] < 3:
                raise ValueError("Not yet")
            return "success"
        
        result = eventually_successful()
        assert result == "success"
        assert call_count[0] == 3
    
    def test_retry_max_retries_exceeded(self):
        """测试超过最大重试次数"""
        call_count = [0]
        
        @ErrorRecovery.retry_on_error(max_retries=2, delay=0.1)
        def always_fails():
            call_count[0] += 1
            raise ValueError("Always fails")
        
        with pytest.raises(ValueError, match="Always fails"):
            always_fails()
        
        assert call_count[0] == 3  # 初始尝试 + 2次重试
    
    def test_retry_with_specific_exceptions(self):
        """测试只重试特定异常"""
        call_count = [0]
        
        @ErrorRecovery.retry_on_error(
            max_retries=3,
            delay=0.1,
            exceptions=(ValueError,)
        )
        def specific_exception():
            call_count[0] += 1
            if call_count[0] == 1:
                raise ValueError("Retry this")
            elif call_count[0] == 2:
                raise TypeError("Don't retry this")
            return "success"
        
        with pytest.raises(TypeError, match="Don't retry this"):
            specific_exception()
        
        assert call_count[0] == 2
    
    def test_fallback_on_error(self):
        """测试降级处理"""
        @ErrorRecovery.with_fallback(fallback_value="fallback")
        def failing_function():
            raise RuntimeError("Error")
        
        result = failing_function()
        assert result == "fallback"
    
    def test_fallback_on_success(self):
        """测试成功时不使用降级值"""
        @ErrorRecovery.with_fallback(fallback_value="fallback")
        def successful_function():
            return "success"
        
        result = successful_function()
        assert result == "success"
    
    def test_fallback_with_none(self):
        """测试降级值为None"""
        @ErrorRecovery.with_fallback(fallback_value=None)
        def failing_function():
            raise RuntimeError("Error")
        
        result = failing_function()
        assert result is None
    
    def test_safe_execute_success(self):
        """测试安全执行成功"""
        def successful_func(x, y):
            return x + y
        
        result = ErrorRecovery.safe_execute(
            successful_func,
            5,
            3,
            fallback_value=0
        )
        assert result == 8
    
    def test_safe_execute_failure(self):
        """测试安全执行失败"""
        def failing_func():
            raise ValueError("Error")
        
        result = ErrorRecovery.safe_execute(
            failing_func,
            fallback_value="default"
        )
        assert result == "default"
    
    def test_retry_with_exponential_backoff(self):
        """测试指数退避重试"""
        call_count = [0]
        start_time = time.time()
        
        def eventually_successful():
            call_count[0] += 1
            if call_count[0] < 3:
                raise ValueError("Not yet")
            return "success"
        
        result = ErrorRecovery.retry_with_exponential_backoff(
            eventually_successful,
            max_retries=3,
            initial_delay=0.1,
            max_delay=1.0
        )
        
        elapsed = time.time() - start_time
        assert result == "success"
        assert call_count[0] == 3
        # 验证延迟: 0.1 + 0.2 = 0.3秒左右
        assert elapsed >= 0.3
    
    def test_retry_convenience_function(self):
        """测试便捷重试函数"""
        call_count = [0]
        
        @retry(max_retries=2, delay=0.1)
        def test_func():
            call_count[0] += 1
            if call_count[0] < 2:
                raise ValueError("Retry")
            return "success"
        
        result = test_func()
        assert result == "success"
        assert call_count[0] == 2
    
    def test_fallback_convenience_function(self):
        """测试便捷降级函数"""
        @fallback(value="default")
        def test_func():
            raise RuntimeError("Error")
        
        result = test_func()
        assert result == "default"
    
    def test_retry_with_args_and_kwargs(self):
        """测试带参数的重试"""
        call_count = [0]
        
        @ErrorRecovery.retry_on_error(max_retries=2, delay=0.1)
        def func_with_args(x, y, z=10):
            call_count[0] += 1
            if call_count[0] < 2:
                raise ValueError("Retry")
            return x + y + z
        
        result = func_with_args(1, 2, z=3)
        assert result == 6
        assert call_count[0] == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
