"""
数据缓存管理模块
提供高效的数据缓存机制，减少重复计算
"""

import time
from typing import Any, Optional, Callable
from collections import OrderedDict
import threading


class DataCache:
    """
    数据缓存管理器
    
    特性:
    - TTL（生存时间）支持
    - LRU（最近最少使用）淘汰策略
    - 线程安全
    - 自动过期清理
    """
    
    def __init__(self, ttl: float = 60.0, max_size: int = 100):
        """
        初始化数据缓存
        
        Args:
            ttl: 缓存有效期（秒），默认60秒
            max_size: 最大缓存条目数，默认100
        """
        self.ttl = ttl
        self.max_size = max_size
        
        # 使用OrderedDict实现LRU
        self.cache = OrderedDict()
        self.timestamps = {}
        
        # 线程锁
        self.lock = threading.RLock()
        
        # 统计信息
        self.hits = 0
        self.misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存数据
        
        Args:
            key: 缓存键
            
        Returns:
            缓存的数据，如果不存在或已过期则返回None
        """
        with self.lock:
            if key not in self.cache:
                self.misses += 1
                return None
            
            # 检查是否过期
            if time.time() - self.timestamps[key] >= self.ttl:
                # 过期，删除
                del self.cache[key]
                del self.timestamps[key]
                self.misses += 1
                return None
            
            # 命中，移到末尾（LRU）
            self.cache.move_to_end(key)
            self.hits += 1
            return self.cache[key]
    
    def set(self, key: str, value: Any):
        """
        设置缓存数据
        
        Args:
            key: 缓存键
            value: 缓存值
        """
        with self.lock:
            # 如果已存在，先删除
            if key in self.cache:
                del self.cache[key]
                del self.timestamps[key]
            
            # 检查是否超过最大大小
            if len(self.cache) >= self.max_size:
                # 删除最旧的条目（LRU）
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
                del self.timestamps[oldest_key]
            
            # 添加新条目
            self.cache[key] = value
            self.timestamps[key] = time.time()
    
    def get_or_compute(self, key: str, compute_func: Callable[[], Any]) -> Any:
        """
        获取缓存数据，如果不存在则计算并缓存
        
        Args:
            key: 缓存键
            compute_func: 计算函数，无参数，返回要缓存的值
            
        Returns:
            缓存的数据或新计算的数据
        """
        # 先尝试获取缓存
        cached_value = self.get(key)
        if cached_value is not None:
            return cached_value
        
        # 缓存未命中，计算新值
        new_value = compute_func()
        self.set(key, new_value)
        return new_value
    
    def delete(self, key: str) -> bool:
        """
        删除缓存条目
        
        Args:
            key: 缓存键
            
        Returns:
            是否成功删除
        """
        with self.lock:
            if key in self.cache:
                del self.cache[key]
                del self.timestamps[key]
                return True
            return False
    
    def clear(self):
        """清空所有缓存"""
        with self.lock:
            self.cache.clear()
            self.timestamps.clear()
            self.hits = 0
            self.misses = 0
    
    def clear_expired(self):
        """清理所有过期缓存"""
        with self.lock:
            current_time = time.time()
            expired_keys = [
                key for key, ts in self.timestamps.items()
                if current_time - ts >= self.ttl
            ]
            for key in expired_keys:
                del self.cache[key]
                del self.timestamps[key]
    
    def get_statistics(self) -> dict:
        """
        获取缓存统计信息
        
        Returns:
            统计信息字典
        """
        with self.lock:
            total_requests = self.hits + self.misses
            hit_rate = self.hits / total_requests if total_requests > 0 else 0.0
            
            return {
                'size': len(self.cache),
                'max_size': self.max_size,
                'hits': self.hits,
                'misses': self.misses,
                'hit_rate': hit_rate,
                'ttl': self.ttl
            }
    
    def __len__(self) -> int:
        """返回缓存条目数量"""
        return len(self.cache)
    
    def __contains__(self, key: str) -> bool:
        """检查键是否存在且未过期"""
        return self.get(key) is not None


class TrendDataCache:
    """
    趋势数据缓存
    
    专门用于缓存趋势数据，支持时间序列数据的高效存储和查询。
    """
    
    def __init__(self, ttl: float = 60.0):
        """
        初始化趋势数据缓存
        
        Args:
            ttl: 缓存有效期（秒）
        """
        self.ttl = ttl
        self.cache = {}
        self.lock = threading.RLock()
    
    def set_trend(self, key: str, trend_data: list):
        """
        设置趋势数据
        
        Args:
            key: 缓存键
            trend_data: 趋势数据列表
        """
        with self.lock:
            self.cache[key] = {
                'data': trend_data,
                'timestamp': time.time()
            }
    
    def get_trend(self, key: str) -> Optional[list]:
        """
        获取趋势数据
        
        Args:
            key: 缓存键
            
        Returns:
            趋势数据列表，如果不存在或已过期则返回None
        """
        with self.lock:
            if key not in self.cache:
                return None
            
            entry = self.cache[key]
            
            # 检查是否过期
            if time.time() - entry['timestamp'] >= self.ttl:
                del self.cache[key]
                return None
            
            return entry['data']
    
    def append_point(self, key: str, point: dict):
        """
        向趋势数据追加数据点
        
        Args:
            key: 缓存键
            point: 数据点
        """
        with self.lock:
            if key not in self.cache:
                self.cache[key] = {
                    'data': [],
                    'timestamp': time.time()
                }
            
            self.cache[key]['data'].append(point)
            self.cache[key]['timestamp'] = time.time()
    
    def clear(self):
        """清空所有缓存"""
        with self.lock:
            self.cache.clear()


class StatisticsCache:
    """
    统计数据缓存
    
    专门用于缓存统计计算结果，支持分层缓存（实时、短期、长期）。
    """
    
    def __init__(self):
        """初始化统计数据缓存"""
        # 实时数据缓存（10秒）
        self.realtime_cache = DataCache(ttl=10.0, max_size=50)
        
        # 短期数据缓存（30秒）
        self.short_term_cache = DataCache(ttl=30.0, max_size=100)
        
        # 长期数据缓存（60秒）
        self.long_term_cache = DataCache(ttl=60.0, max_size=200)
    
    def get_realtime(self, key: str) -> Optional[Any]:
        """获取实时数据"""
        return self.realtime_cache.get(key)
    
    def set_realtime(self, key: str, value: Any):
        """设置实时数据"""
        self.realtime_cache.set(key, value)
    
    def get_short_term(self, key: str) -> Optional[Any]:
        """获取短期数据"""
        return self.short_term_cache.get(key)
    
    def set_short_term(self, key: str, value: Any):
        """设置短期数据"""
        self.short_term_cache.set(key, value)
    
    def get_long_term(self, key: str) -> Optional[Any]:
        """获取长期数据"""
        return self.long_term_cache.get(key)
    
    def set_long_term(self, key: str, value: Any):
        """设置长期数据"""
        self.long_term_cache.set(key, value)
    
    def clear_all(self):
        """清空所有缓存"""
        self.realtime_cache.clear()
        self.short_term_cache.clear()
        self.long_term_cache.clear()
    
    def get_statistics(self) -> dict:
        """获取所有缓存的统计信息"""
        return {
            'realtime': self.realtime_cache.get_statistics(),
            'short_term': self.short_term_cache.get_statistics(),
            'long_term': self.long_term_cache.get_statistics()
        }
