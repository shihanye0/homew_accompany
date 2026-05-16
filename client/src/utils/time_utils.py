"""
时间处理工具
统一使用北京时间（UTC+8）24小时制
"""

from datetime import datetime, timedelta
from typing import Optional


# 北京时区偏移量
BEIJING_OFFSET = timedelta(hours=8)


def parse_server_time(time_str: str) -> Optional[datetime]:
    """
    解析服务器返回的时间字符串
    服务器返回的是UTC时间，需要转换为北京时间
    
    Args:
        time_str: 时间字符串（ISO格式）
        
    Returns:
        datetime: 北京时间
    """
    if not time_str:
        return None
    
    try:
        # 移除'Z'后缀（表示UTC时间）
        if time_str.endswith('Z'):
            time_str = time_str[:-1]
        
        # 解析UTC时间
        utc_time = datetime.fromisoformat(time_str)
        
        # 转换为北京时间
        beijing_time = utc_time + BEIJING_OFFSET
        
        return beijing_time
    except Exception as e:
        print(f"解析时间失败: {time_str}, 错误: {e}")
        return None


def format_time_24h(dt: Optional[datetime], format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化为24小时制时间字符串
    
    Args:
        dt: datetime对象
        format_str: 格式化字符串，默认：YYYY-MM-DD HH:MM:SS
        
    Returns:
        str: 格式化后的时间字符串
    """
    if dt is None:
        return "未知时间"
    
    return dt.strftime(format_str)


def format_message_time(time_str: str) -> str:
    """
    格式化消息时间（包含年月日）

    Args:
        time_str: 服务器返回的时间字符串

    Returns:
        str: 格式化后的时间（24小时制，YYYY-MM-DD HH:MM）
    """
    dt = parse_server_time(time_str)
    return format_time_24h(dt, "%Y-%m-%d %H:%M")


def format_datetime(time_str: str) -> str:
    """
    格式化日期时间（YYYY-MM-DD HH:MM格式）
    
    Args:
        time_str: 服务器返回的时间字符串
        
    Returns:
        str: 格式化后的日期时间（24小时制）
    """
    dt = parse_server_time(time_str)
    return format_time_24h(dt, "%Y-%m-%d %H:%M")


def format_full_datetime(time_str: str) -> str:
    """
    格式化完整日期时间（YYYY-MM-DD HH:MM:SS格式）
    
    Args:
        time_str: 服务器返回的时间字符串
        
    Returns:
        str: 格式化后的完整日期时间（24小时制）
    """
    dt = parse_server_time(time_str)
    return format_time_24h(dt, "%Y-%m-%d %H:%M:%S")


def get_beijing_now() -> datetime:
    """
    获取当前北京时间
    
    Returns:
        datetime: 当前北京时间
    """
    # 获取系统UTC时间并转换为北京时间
    utc_now = datetime.utcnow()
    return utc_now + BEIJING_OFFSET


def format_beijing_now(format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化当前北京时间
    
    Args:
        format_str: 格式化字符串
        
    Returns:
        str: 格式化后的当前北京时间
    """
    return get_beijing_now().strftime(format_str)


def to_utc_iso(beijing_time: datetime) -> str:
    """
    将北京时间转换为UTC ISO格式字符串（用于发送给服务器）
    
    Args:
        beijing_time: 北京时间
        
    Returns:
        str: UTC ISO格式字符串
    """
    utc_time = beijing_time - BEIJING_OFFSET
    return utc_time.isoformat() + 'Z'


# 测试函数
if __name__ == '__main__':
    # 测试解析服务器时间
    test_time = "2026-01-24T04:27:00Z"  # UTC时间
    beijing_time = parse_server_time(test_time)
    print(f"服务器时间: {test_time}")
    print(f"北京时间: {beijing_time}")
    print(f"格式化（HH:MM）: {format_message_time(test_time)}")
    print(f"格式化（完整）: {format_full_datetime(test_time)}")
    
    # 测试当前时间
    print(f"\n当前北京时间: {format_beijing_now()}")
