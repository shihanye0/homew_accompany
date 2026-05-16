"""
测试数据同步功能
"""

import sys
import os
import asyncio

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api.http_client import APIClient
from data.local_db import DatabaseManager
from api.data_sync import DataSyncManager

async def test_data_sync():
    """测试数据同步"""
    
    print("=" * 60)
    print("数据同步测试")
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
    
    # 3. 检查网络
    print("\n2. 检查网络连接...")
    if sync_manager.check_network():
        print("✓ 网络连接正常")
    else:
        print("✗ 网络连接失败")
        return
    
    # 4. 获取同步状态
    print("\n3. 获取同步状态...")
    status = sync_manager.get_sync_status()
    print(f"   未同步会话: {status['unsynced_data']['sessions']}")
    print(f"   未同步事件: {status['unsynced_data']['events']}")
    print(f"   未同步专注度记录: {status['unsynced_data']['focus_records']}")
    print(f"   总计: {status['unsynced_data']['total']}")
    
    if status['unsynced_data']['total'] == 0:
        print("\n✓ 没有需要同步的数据")
        return
    
    # 5. 执行同步
    print("\n4. 开始同步数据...")
    result = await sync_manager.sync_all()
    
    print(f"\n同步结果:")
    print(f"   状态: {result['status']}")
    print(f"   会话: 总计={result['sessions']['total']}, "
          f"成功={result['sessions']['synced']}, "
          f"失败={result['sessions']['failed']}")
    print(f"   事件: 总计={result['events']['total']}, "
          f"成功={result['events']['synced']}, "
          f"失败={result['events']['failed']}")
    print(f"   专注度: 总计={result['focus_records']['total']}, "
          f"成功={result['focus_records']['synced']}, "
          f"失败={result['focus_records']['failed']}")
    
    if result['status'] == 'success':
        print("\n✓ 数据同步成功！")
    else:
        print(f"\n✗ 数据同步失败: {result.get('message', '未知错误')}")
    
    # 6. 再次检查同步状态
    print("\n5. 验证同步结果...")
    status = sync_manager.get_sync_status()
    print(f"   剩余未同步数据: {status['unsynced_data']['total']}")
    
    print("\n" + "=" * 60)
    print("提示：运行 'python server/check_database_data.py' 检查MySQL数据")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_data_sync())
