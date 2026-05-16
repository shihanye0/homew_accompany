"""
Redis缓存系统测试
"""

import pytest
import asyncio
import time
from app.core.cache import (
    CacheManager,
    UserCache,
    StatisticsCache,
    SessionCache
)


@pytest.mark.asyncio
async def test_cache_set_get():
    """测试缓存设置和获取"""
    cache = CacheManager("redis://localhost:6379/1", default_ttl=60)
    
    # 设置缓存
    await cache.set("test_key", "test_value")
    
    # 获取缓存
    value = await cache.get("test_key")
    
    assert value == "test_value"
    
    # 清理
    await cache.delete("test_key")


@pytest.mark.asyncio
async def test_cache_dict_value():
    """测试缓存字典值"""
    cache = CacheManager("redis://localhost:6379/1")
    
    test_dict = {
        "id": 1,
        "name": "测试用户",
        "age": 25
    }
    
    await cache.set("test_dict", test_dict)
    value = await cache.get("test_dict")
    
    assert value == test_dict
    assert value["name"] == "测试用户"
    
    await cache.delete("test_dict")


@pytest.mark.asyncio
async def test_cache_ttl():
    """测试缓存过期"""
    cache = CacheManager("redis://localhost:6379/1")
    
    # 设置1秒过期
    await cache.set("test_ttl", "value", ttl=1)
    
    # 立即获取应该存在
    value = await cache.get("test_ttl")
    assert value == "value"
    
    # 等待2秒后应该过期
    await asyncio.sleep(2)
    value = await cache.get("test_ttl")
    assert value is None


@pytest.mark.asyncio
async def test_cache_delete():
    """测试缓存删除"""
    cache = CacheManager("redis://localhost:6379/1")
    
    await cache.set("test_delete", "value")
    
    # 确认存在
    value = await cache.get("test_delete")
    assert value == "value"
    
    # 删除
    await cache.delete("test_delete")
    
    # 确认已删除
    value = await cache.get("test_delete")
    assert value is None


@pytest.mark.asyncio
async def test_cache_clear_pattern():
    """测试模式清除"""
    cache = CacheManager("redis://localhost:6379/1")
    
    # 设置多个缓存
    await cache.set("user:1", "user1")
    await cache.set("user:2", "user2")
    await cache.set("user:3", "user3")
    await cache.set("session:1", "session1")
    
    # 清除user:*模式
    await cache.clear_pattern("user:*")
    
    # 确认user缓存已清除
    assert await cache.get("user:1") is None
    assert await cache.get("user:2") is None
    assert await cache.get("user:3") is None
    
    # 确认session缓存未受影响
    assert await cache.get("session:1") == "session1"
    
    # 清理
    await cache.delete("session:1")


@pytest.mark.asyncio
async def test_cache_stats():
    """测试缓存统计"""
    cache = CacheManager("redis://localhost:6379/1")
    
    # 重置统计
    cache.hits = 0
    cache.misses = 0
    cache.errors = 0
    
    # 设置缓存
    await cache.set("test_stats", "value")
    
    # 命中
    await cache.get("test_stats")
    assert cache.hits == 1
    
    # 未命中
    await cache.get("nonexistent")
    assert cache.misses == 1
    
    # 获取统计
    stats = cache.get_stats()
    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["hit_rate"] == 50.0
    assert stats["total_requests"] == 2
    
    # 清理
    await cache.delete("test_stats")


@pytest.mark.asyncio
async def test_user_cache():
    """测试用户缓存"""
    cache_manager = CacheManager("redis://localhost:6379/1")
    user_cache = UserCache(cache_manager)
    
    user_data = {
        "id": 1,
        "username": "testuser",
        "nickname": "测试用户",
        "role": "student"
    }
    
    # 设置用户缓存
    await user_cache.set_user(1, user_data)
    
    # 获取用户缓存
    cached = await user_cache.get_user(1)
    assert cached == user_data
    assert cached["username"] == "testuser"
    
    # 使缓存失效
    await user_cache.invalidate_user(1)
    cached = await user_cache.get_user(1)
    assert cached is None


@pytest.mark.asyncio
async def test_statistics_cache():
    """测试统计缓存"""
    cache_manager = CacheManager("redis://localhost:6379/1")
    stats_cache = StatisticsCache(cache_manager)
    
    stats_data = {
        "date": "2026-02-03",
        "focus_score": 85.5,
        "study_duration": 7200
    }
    
    # 设置统计缓存
    await stats_cache.set_daily_stats(1, "2026-02-03", stats_data)
    
    # 获取统计缓存
    cached = await stats_cache.get_daily_stats(1, "2026-02-03")
    assert cached == stats_data
    assert cached["focus_score"] == 85.5
    
    # 使用户统计缓存失效
    await stats_cache.invalidate_user_stats(1)
    cached = await stats_cache.get_daily_stats(1, "2026-02-03")
    assert cached is None


@pytest.mark.asyncio
async def test_session_cache():
    """测试会话缓存"""
    cache_manager = CacheManager("redis://localhost:6379/1")
    session_cache = SessionCache(cache_manager)
    
    session_data = {
        "id": 1,
        "user_id": 1,
        "start_time": "2026-02-03T10:00:00",
        "focus_score": 90.0
    }
    
    # 设置会话缓存
    await session_cache.set_session(1, session_data)
    
    # 获取会话缓存
    cached = await session_cache.get_session(1)
    assert cached == session_data
    assert cached["focus_score"] == 90.0
    
    # 使缓存失效
    await session_cache.invalidate_session(1)
    cached = await session_cache.get_session(1)
    assert cached is None


@pytest.mark.asyncio
async def test_concurrent_cache_access():
    """测试并发缓存访问"""
    cache = CacheManager("redis://localhost:6379/1")
    
    async def set_and_get(key: str, value: str):
        await cache.set(key, value)
        result = await cache.get(key)
        await cache.delete(key)
        return result
    
    # 并发执行10个操作
    tasks = [
        set_and_get(f"concurrent:{i}", f"value{i}")
        for i in range(10)
    ]
    
    results = await asyncio.gather(*tasks)
    
    # 验证所有操作成功
    for i, result in enumerate(results):
        assert result == f"value{i}"


@pytest.mark.asyncio
async def test_cache_performance():
    """测试缓存性能"""
    cache = CacheManager("redis://localhost:6379/1")
    
    # 设置缓存
    await cache.set("perf_test", "value")
    
    # 测试100次获取
    start = time.time()
    for _ in range(100):
        await cache.get("perf_test")
    duration = time.time() - start
    
    avg_time = duration / 100 * 1000  # 转换为毫秒
    
    print(f"\n缓存性能测试:")
    print(f"  100次获取总耗时: {duration:.3f}s")
    print(f"  平均响应时间: {avg_time:.2f}ms")
    
    # 验证性能目标: <50ms
    assert avg_time < 50, f"缓存响应时间过慢: {avg_time:.2f}ms"
    
    # 清理
    await cache.delete("perf_test")


@pytest.mark.asyncio
async def test_cache_degradation():
    """测试缓存降级"""
    # 使用错误的Redis URL
    cache = CacheManager("redis://invalid:9999/0")
    
    # 缓存应该被禁用
    assert cache.enabled is False
    
    # 操作不应该抛出异常
    await cache.set("test", "value")
    value = await cache.get("test")
    assert value is None
    
    await cache.delete("test")
    await cache.clear_pattern("test:*")
    
    # 统计应该正常工作
    stats = cache.get_stats()
    assert stats["enabled"] is False


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "-s"])
