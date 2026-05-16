"""
测试会话同步功能
"""

import sys
import os
import asyncio

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api.http_client import APIClient
from data.local_db import DatabaseManager
from api.data_sync import DataSyncManager

async def test_session_sync():
    """测试会话同步"""
    
    print("=" * 60)
    print("会话同步测试")
    print("=" * 60)
    
    # 1. 创建客户端
    print("\n1. 初始化客户端...")
    api_client = APIClient()
    local_db = DatabaseManager()
    sync_manager = DataSyncManager(api_client, local_db)
    
    # 2. 检查Token
    if not api_client.get_token():
        print("✗ 未找到Token，请先登录")
        return
    print("✓ Token有效")
    
    # 3. 同步会话
    print("\n2. 同步会话数据...")
    result = await sync_manager.sync_sessions()
    
    print(f"\n同步结果:")
    print(f"   总计: {result['total']}")
    print(f"   成功: {result['synced']}")
    print(f"   失败: {result['failed']}")
    
    if result['synced'] > 0:
        print("\n✓ 会话同步成功！")
        print("\n运行以下命令检查MySQL数据:")
        print("python server/check_database_data.py")
    else:
        print("\n✗ 会话同步失败")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    asyncio.run(test_session_sync())
