"""
客户端错误恢复
提供重试和降级处理机制
"""

import time
import logging
from typing import Callable, Any, Optional, TypeVar, cast
from functools import wraps

logger = logging.getLogger(__name__)

T = TypeVar('T')


class ErrorRecovery:
    """客户端错误恢复"""
    
    @staticmethod
    def retry_on_error(
        max_retries: int = 3,
        delay: float = 1.0,
        backoff: float = 2.0,
        exceptions: tuple = (Exception,)
    ):
        """
        错误重试装饰器
        
        Args:
            max_retries: 最大重试次数
            delay: 初始延迟时间(秒)
            backoff: 延迟时间倍增因子
            exceptions: 需要重试的异常类型元组
            
        Returns:
            装饰器函数
        """
        def decorator(func: Callable[..., T]) -> Callable[..., T]:
            @wraps(func)
            def wrapper(*args, **kwargs) -> T:
                retries = 0
                current_delay = delay
                last_exception = None
                
                while retries <= max_retries:
                    try:
                        return func(*args, **kwargs)
                    except exceptions as e:
                        last_exception = e
                        retries += 1
                        
                        if retries > max_retries:
                            logger.error(
                                f"重试{max_retries}次后仍然失败: {func.__name__}",
                                extra={
                                    "function": func.__name__,
                                    "error": str(e),
                                    "retries": retries
                                }
                            )
                            raise
                        
                        logger.warning(
                            f"操作失败,{current_delay:.1f}秒后重试 ({retries}/{max_retries}): {func.__name__}",
                            extra={
                                "function": func.__name__,
                                "error": str(e),
                                "retry": retries,
                                "delay": current_delay
                            }
                        )
                        
                        time.sleep(current_delay)
                        current_delay *= backoff
                
                # 理论上不会到达这里,但为了类型安全
                if last_exception:
                    raise last_exception
                raise RuntimeError("Unexpected error in retry logic")
            
            return cast(Callable[..., T], wrapper)
        return decorator
    
    @staticmethod
    def with_fallback(fallback_value: Any = None, log_error: bool = True):
        """
        降级处理装饰器
        
        Args:
            fallback_value: 发生错误时返回的降级值
            log_error: 是否记录错误日志
            
        Returns:
            装饰器函数
        """
        def decorator(func: Callable[..., T]) -> Callable[..., T]:
            @wraps(func)
            def wrapper(*args, **kwargs) -> T:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if log_error:
                        logger.warning(
                            f"操作失败,使用降级值: {func.__name__}",
                            extra={
                                "function": func.__name__,
                                "error": str(e),
                                "fallback_value": fallback_value
                            }
                        )
                    return cast(T, fallback_value)
            
            return cast(Callable[..., T], wrapper)
        return decorator
    
    @staticmethod
    def safe_execute(
        func: Callable[..., T],
        *args,
        fallback_value: Any = None,
        log_error: bool = True,
        **kwargs
    ) -> T:
        """
        安全执行函数,发生错误时返回降级值
        
        Args:
            func: 要执行的函数
            *args: 函数参数
            fallback_value: 降级值
            log_error: 是否记录错误
            **kwargs: 函数关键字参数
            
        Returns:
            函数返回值或降级值
        """
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if log_error:
                logger.warning(
                    f"安全执行失败: {func.__name__}",
                    extra={
                        "function": func.__name__,
                        "error": str(e),
                        "fallback_value": fallback_value
                    }
                )
            return cast(T, fallback_value)
    
    @staticmethod
    def retry_with_exponential_backoff(
        func: Callable[..., T],
        *args,
        max_retries: int = 3,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        exceptions: tuple = (Exception,),
        **kwargs
    ) -> T:
        """
        使用指数退避策略重试函数
        
        Args:
            func: 要执行的函数
            *args: 函数参数
            max_retries: 最大重试次数
            initial_delay: 初始延迟(秒)
            max_delay: 最大延迟(秒)
            exceptions: 需要重试的异常类型
            **kwargs: 函数关键字参数
            
        Returns:
            函数返回值
            
        Raises:
            最后一次执行的异常
        """
        delay = initial_delay
        last_exception = None
        
        for attempt in range(max_retries + 1):
            try:
                return func(*args, **kwargs)
            except exceptions as e:
                last_exception = e
                
                if attempt >= max_retries:
                    logger.error(
                        f"指数退避重试失败: {func.__name__}",
                        extra={
                            "function": func.__name__,
                            "attempts": attempt + 1,
                            "error": str(e)
                        }
                    )
                    raise
                
                logger.warning(
                    f"重试 {attempt + 1}/{max_retries}: {func.__name__}",
                    extra={
                        "function": func.__name__,
                        "attempt": attempt + 1,
                        "delay": delay,
                        "error": str(e)
                    }
                )
                
                time.sleep(delay)
                delay = min(delay * 2, max_delay)
        
        # 理论上不会到达这里
        if last_exception:
            raise last_exception
        raise RuntimeError("Unexpected error in retry logic")


# 便捷函数
def retry(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """重试装饰器的便捷函数"""
    return ErrorRecovery.retry_on_error(
        max_retries=max_retries,
        delay=delay,
        backoff=backoff
    )


def fallback(value: Any = None):
    """降级装饰器的便捷函数"""
    return ErrorRecovery.with_fallback(fallback_value=value)
