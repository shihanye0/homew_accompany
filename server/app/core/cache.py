"""
Redis缓存管理模块
"""

import json
import logging
from typing import Any, Dict, Optional
import redis
from redis.exceptions import RedisError

from ..config import settings

logger = logging.getLogger(__name__)


class CacheManager:
    """
    缓存管理器
    
    提供统一的Redis缓存接口,支持降级处理
    """
    
    def __init__(self, redis_url: str, default_ttl: int = 300):
        """
        初始化缓存管理器
        
        Args:
            redis_url: Redis连接URL
            default_ttl: 默认过期时间(秒)
        """
        self.default_ttl = default_ttl
        self.enabled = settings.CACHE_ENABLED
        self.redis_client = None
        
        # 统计信息
        self.hits = 0
        self.misses = 0
        self.errors = 0
        
        if self.enabled:
            try:
                self.redis_client = redis.from_url(
                    redis_url,
                    decode_responses=True,
                    max_connections=settings.REDIS_MAX_CONNECTIONS,
                    password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None
                )
                # 测试连接
                self.redis_client.ping()
                logger.info(f"Redis连接成功: {redis_url}")
            except Exception as e:
                logger.error(f"Redis连接失败: {e}")
                logger.warning("缓存将在降级模式下运行")
                self.enabled = False
                self.redis_client = None
    
    async def get(self, key: str) -> Optional[Any]:
        """
        获取缓存
        
        Args:
            key: 缓存键
            
        Returns:
            缓存值,不存在返回None
        """
        if not self.enabled or not self.redis_client:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value is not None:
                self.hits += 1
                # 尝试解析JSON
                try:
                    return json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    return value
            else:
                self.misses += 1
                return None
        except RedisError as e:
            self.errors += 1
            logger.warning(f"缓存获取失败: {key}, 错误: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """
        设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间(秒),None使用默认值
        """
        if not self.enabled or not self.redis_client:
            return
        
        try:
            # 序列化值
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            elif not isinstance(value, str):
                value = str(value)
            
            # 设置缓存
            expire_time = ttl if ttl is not None else self.default_ttl
            self.redis_client.setex(key, expire_time, value)
        except RedisError as e:
            self.errors += 1
            logger.warning(f"缓存设置失败: {key}, 错误: {e}")
    
    async def delete(self, key: str):
        """
        删除缓存
        
        Args:
            key: 缓存键
        """
        if not self.enabled or not self.redis_client:
            return
        
        try:
            self.redis_client.delete(key)
        except RedisError as e:
            self.errors += 1
            logger.warning(f"缓存删除失败: {key}, 错误: {e}")
    
    async def clear_pattern(self, pattern: str):
        """
        删除匹配模式的所有缓存
        
        Args:
            pattern: 匹配模式,如 "user:*"
        """
        if not self.enabled or not self.redis_client:
            return
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                self.redis_client.delete(*keys)
                logger.info(f"清除缓存: {pattern}, 数量: {len(keys)}")
        except RedisError as e:
            self.errors += 1
            logger.warning(f"缓存清除失败: {pattern}, 错误: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息
        
        Returns:
            统计信息字典
        """
        total = self.hits + self.misses
        hit_rate = self.hits / total if total > 0 else 0.0
        
        stats = {
            "enabled": self.enabled,
            "hits": self.hits,
            "misses": self.misses,
            "errors": self.errors,
            "hit_rate": round(hit_rate * 100, 2),
            "total_requests": total
        }
        
        # 如果Redis可用,获取更多信息
        if self.enabled and self.redis_client:
            try:
                info = self.redis_client.info()
                stats.update({
                    "redis_version": info.get("redis_version"),
                    "used_memory_human": info.get("used_memory_human"),
                    "connected_clients": info.get("connected_clients"),
                    "total_commands_processed": info.get("total_commands_processed")
                })
            except RedisError as e:
                logger.warning(f"获取Redis信息失败: {e}")
        
        return stats


class UserCache:
    """用户缓存"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache = cache_manager
        self.ttl = settings.CACHE_USER_TTL
    
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """获取用户信息"""
        key = f"user:{user_id}"
        return await self.cache.get(key)
    
    async def set_user(self, user_id: int, user_data: Dict):
        """缓存用户信息"""
        key = f"user:{user_id}"
        await self.cache.set(key, user_data, self.ttl)
    
    async def invalidate_user(self, user_id: int):
        """使用户缓存失效"""
        key = f"user:{user_id}"
        await self.cache.delete(key)


class StatisticsCache:
    """统计数据缓存"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache = cache_manager
        self.ttl = settings.CACHE_STATS_TTL
    
    async def get_daily_stats(self, user_id: int, date: str) -> Optional[Dict]:
        """获取每日统计"""
        key = f"stats:daily:{user_id}:{date}"
        return await self.cache.get(key)
    
    async def set_daily_stats(self, user_id: int, date: str, stats: Dict):
        """缓存每日统计"""
        key = f"stats:daily:{user_id}:{date}"
        await self.cache.set(key, stats, self.ttl)
    
    async def get_weekly_stats(self, user_id: int, week: str) -> Optional[Dict]:
        """获取每周统计"""
        key = f"stats:weekly:{user_id}:{week}"
        return await self.cache.get(key)
    
    async def set_weekly_stats(self, user_id: int, week: str, stats: Dict):
        """缓存每周统计"""
        key = f"stats:weekly:{user_id}:{week}"
        await self.cache.set(key, stats, self.ttl)
    
    async def invalidate_user_stats(self, user_id: int):
        """使用户所有统计缓存失效"""
        pattern = f"stats:*:{user_id}:*"
        await self.cache.clear_pattern(pattern)


class SessionCache:
    """会话缓存"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache = cache_manager
        self.ttl = settings.CACHE_SESSION_TTL
    
    async def get_session(self, session_id: int) -> Optional[Dict]:
        """获取会话信息"""
        key = f"session:{session_id}"
        return await self.cache.get(key)
    
    async def set_session(self, session_id: int, session_data: Dict):
        """缓存会话信息"""
        key = f"session:{session_id}"
        await self.cache.set(key, session_data, self.ttl)
    
    async def invalidate_session(self, session_id: int):
        """使会话缓存失效"""
        key = f"session:{session_id}"
        await self.cache.delete(key)
    
    async def get_user_sessions(self, user_id: int) -> Optional[Dict]:
        """获取用户会话列表"""
        key = f"sessions:user:{user_id}"
        return await self.cache.get(key)
    
    async def set_user_sessions(self, user_id: int, sessions: Dict):
        """缓存用户会话列表"""
        key = f"sessions:user:{user_id}"
        await self.cache.set(key, sessions, self.ttl)
    
    async def invalidate_user_sessions(self, user_id: int):
        """使用户会话列表缓存失效"""
        key = f"sessions:user:{user_id}"
        await self.cache.delete(key)


# 创建全局缓存实例
cache_manager = CacheManager(
    redis_url=settings.REDIS_URL,
    default_ttl=settings.CACHE_DEFAULT_TTL
)

user_cache = UserCache(cache_manager)
statistics_cache = StatisticsCache(cache_manager)
session_cache = SessionCache(cache_manager)
