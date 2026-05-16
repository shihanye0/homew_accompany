"""
时区转换工具

将UTC时间转换为中国本地时间(UTC+8)
统一使用24小时制北京时间
"""

from datetime import datetime, timedelta
from typing import Optional
import pytz

# 中国时区偏移量 (UTC+8)
CHINA_TIMEZONE_OFFSET = timedelta(hours=8)

# 北京时区
BEIJING_TZ = pytz.timezone('Asia/Shanghai')


def utc_to_local(utc_time: datetime) -> datetime:
    """
    将UTC时间转换为中国本地时间
    
    Args:
        utc_time: UTC时间
        
    Returns:
        datetime: 本地时间 (UTC+8)
    """
    if utc_time is None:
        return None
    return utc_time + CHINA_TIMEZONE_OFFSET


def local_to_utc(local_time: datetime) -> datetime:
    """
    将中国本地时间转换为UTC时间
    
    Args:
        local_time: 本地时间 (UTC+8)
        
    Returns:
        datetime: UTC时间
    """
    if local_time is None:
        return None
    return local_time - CHINA_TIMEZONE_OFFSET


def format_local_time(utc_time: Optional[datetime], format_str: str = "%Y-%m-%d %H:%M:%S") -> Optional[str]:
    """
    将UTC时间格式化为本地时间字符串（24小时制）
    
    Args:
        utc_time: UTC时间
        format_str: 格式化字符串，默认24小时制
        
    Returns:
        str: 格式化后的本地时间字符串（24小时制）
    """
    if utc_time is None:
        return None
    
    local_time = utc_to_local(utc_time)
    return local_time.strftime(format_str)


def get_beijing_time() -> datetime:
    """
    获取当前北京时间
    
    Returns:
        datetime: 当前北京时间
    """
    return datetime.now(BEIJING_TZ).replace(tzinfo=None)


def format_beijing_time_24h(dt: Optional[datetime]) -> Optional[str]:
    """
    格式化为24小时制北京时间字符串
    
    Args:
        dt: datetime对象（UTC时间或naive时间）
        
    Returns:
        str: 24小时制时间字符串，格式：YYYY-MM-DD HH:MM:SS
    """
    if dt is None:
        return None
    
    # 如果是UTC时间，转换为北京时间
    if dt.tzinfo is not None:
        beijing_time = dt.astimezone(BEIJING_TZ).replace(tzinfo=None)
    else:
        # 假设是UTC时间
        beijing_time = utc_to_local(dt)
    
    return beijing_time.strftime("%Y-%m-%d %H:%M:%S")


def to_iso_local(utc_time: Optional[datetime]) -> Optional[str]:
    """
    将UTC时间转换为本地时间的ISO格式字符串
    
    Args:
        utc_time: UTC时间
        
    Returns:
        str: ISO格式的本地时间字符串
    """
    if utc_time is None:
        return None
    
    local_time = utc_to_local(utc_time)
    return local_time.isoformat()
