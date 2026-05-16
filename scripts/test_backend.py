"""
后端API测试脚本
"""

import asyncio
import aiohttp


async def test_api():
    """测试后端API"""
    base_url = "http://localhost:8000"
    
    print("=" * 50)
    print("测试后端API")
    print("=" * 50)
    
    async with aiohttp.ClientSession() as session:
        # 1. 测试健康检查
        print("\n1. 测试健康检查...")
        async with session.get(f"{base_url}/health") as response:
            data = await response.json()
            print(f"   状态: {response.status}")
            print(f"   响应: {data}")
        
        # 2. 测试用户注册
        print("\n2. 测试用户注册...")
        register_data = {
            "username": "testuser",
            "password": "test123456",
            "nickname": "测试用户",
            "phone": "13800138000"
        }
        try:
            async with session.post(
                f"{base_url}/api/v1/auth/register",
                json=register_data
            ) as response:
                data = await response.json()
                print(f"   状态: {response.status}")
                print(f"   响应: {data}")
        except Exception as e:
            print(f"   错误: {e}")
        
        # 3. 测试用户登录
        print("\n3. 测试用户登录...")
        login_data = aiohttp.FormData()
        login_data.add_field('username', 'testuser')
        login_data.add_field('password', 'test123456')
        
        try:
            async with session.post(
                f"{base_url}/api/v1/auth/login",
                data=login_data
            ) as response:
                data = await response.json()
                print(f"   状态: {response.status}")
                print(f"   响应: {data}")
                token = data.get('access_token')
        except Exception as e:
            print(f"   错误: {e}")
            return
        
        # 4. 测试获取当前用户信息
        print("\n4. 测试获取当前用户信息...")
        headers = {"Authorization": f"Bearer {token}"}
        try:
            async with session.get(
                f"{base_url}/api/v1/auth/me",
                headers=headers
            ) as response:
                data = await response.json()
                print(f"   状态: {response.status}")
                print(f"   响应: {data}")
        except Exception as e:
            print(f"   错误: {e}")
    
    print("\n" + "=" * 50)
    print("测试完成！")
    print("=" * 50)


if __name__ == "__main__":
    print("请确保后端服务器正在运行 (python server/run_server.py)")
    print("按Enter键开始测试...")
    input()
    
    asyncio.run(test_api())
