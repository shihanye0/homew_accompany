"""
异步密码哈希测试
"""

import pytest
import asyncio
import time
from app.core.security import AsyncPasswordHasher, get_password_hash_async, verify_password_async


@pytest.mark.asyncio
async def test_hash_password():
    """测试异步密码哈希功能"""
    hasher = AsyncPasswordHasher()
    password = "test123"
    
    hashed = await hasher.hash_password(password)
    
    assert hashed != password
    assert len(hashed) > 0
    assert hashed.startswith("$2b$")  # bcrypt格式
    
    hasher.shutdown()


@pytest.mark.asyncio
async def test_verify_password():
    """测试异步密码验证功能"""
    hasher = AsyncPasswordHasher()
    password = "test123"
    
    hashed = await hasher.hash_password(password)
    result = await hasher.verify_password(password, hashed)
    
    assert result is True
    
    # 测试错误密码
    wrong_result = await hasher.verify_password("wrong", hashed)
    assert wrong_result is False
    
    hasher.shutdown()


@pytest.mark.asyncio
async def test_concurrent_hashing():
    """测试并发哈希"""
    hasher = AsyncPasswordHasher(max_workers=4)
    passwords = [f"password{i}" for i in range(10)]
    
    start_time = time.time()
    
    # 并发哈希多个密码
    tasks = [hasher.hash_password(pwd) for pwd in passwords]
    hashed_passwords = await asyncio.gather(*tasks)
    
    duration = time.time() - start_time
    
    # 验证所有密码都被正确哈希
    assert len(hashed_passwords) == len(passwords)
    for hashed in hashed_passwords:
        assert hashed.startswith("$2b$")
    
    # 并发哈希应该比串行快
    print(f"并发哈希10个密码耗时: {duration:.2f}s")
    
    hasher.shutdown()


@pytest.mark.asyncio
async def test_error_handling():
    """测试错误处理"""
    hasher = AsyncPasswordHasher()
    
    # 测试空密码
    with pytest.raises(ValueError):
        await hasher.hash_password("")
    
    # 测试空密码验证
    result = await hasher.verify_password("", "hash")
    assert result is False
    
    result = await hasher.verify_password("password", "")
    assert result is False
    
    hasher.shutdown()


@pytest.mark.asyncio
async def test_performance_improvement():
    """测试性能改善"""
    hasher = AsyncPasswordHasher()
    password = "test123"
    
    # 测试单个哈希的性能
    start_time = time.time()
    await hasher.hash_password(password)
    single_duration = time.time() - start_time
    
    print(f"单个密码哈希耗时: {single_duration*1000:.2f}ms")
    
    # 测试并发哈希的性能
    start_time = time.time()
    tasks = [hasher.hash_password(password) for _ in range(5)]
    await asyncio.gather(*tasks)
    concurrent_duration = time.time() - start_time
    
    print(f"并发5个密码哈希耗时: {concurrent_duration*1000:.2f}ms")
    print(f"平均每个: {concurrent_duration*1000/5:.2f}ms")
    
    # 并发应该比串行快
    assert concurrent_duration < single_duration * 5
    
    hasher.shutdown()


@pytest.mark.asyncio
async def test_global_async_functions():
    """测试全局异步函数"""
    password = "test123"
    
    # 测试全局异步哈希函数
    hashed = await get_password_hash_async(password)
    assert hashed.startswith("$2b$")
    
    # 测试全局异步验证函数
    result = await verify_password_async(password, hashed)
    assert result is True
    
    wrong_result = await verify_password_async("wrong", hashed)
    assert wrong_result is False


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "-s"])
