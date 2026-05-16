"""
测试数据同步线程安全修复
"""

import sys
import os
import asyncio

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api.http_client import APIClient
from api.data_sync import DataSyncManager
from data.local_db import LocalDatabase


def test_thread_safe_sync():
    """测试线程安全的数据同步"""
    
    print("=" * 60)
    print("测试线程安全的数据同步")
    print("=" * 60)
    
    # 创建API客户端
    api_client = APIClient(base_url="http://localhost:8000")
    
    # 模拟登录
    print("\n1. 模拟登录...")
    username = input("请输入用户名: ")
    password = input("请输入密码: ")
    
    success = api_client.login(username, password)
    if not success:
        print("✗ 登录失败")
        return
    
    print("✓ 登录成功")
    
    # 创建数据同步管理器（不传入local_db）
    print("\n2. 创建数据同步管理器...")
    sync_manager = DataSyncManager(api_client, None)
    print("✓ 数据同步管理器已创建（未初始化数据库）")
    
    # 在独立线程中测试同步
    print("\n3. 测试线程安全同步...")
    
    def sync_in_thread():
        """在线程中运行同步"""
        import threading
        
        def run_sync():
            # 在线程中创建独立的数据库连接
            local_db = LocalDatabase()
            print(f"   线程 {threading.current_thread().ident}: 创建数据库连接")
            
            # 设置数据库连接
            sync_manager.local_db = local_db
            
            # 运行同步
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(sync_manager.sync_all())
                print(f"\n✓ 同步完成: {result}")
            except Exception as e:
                print(f"\n✗ 同步失败: {e}")
                import traceback
                traceback.print_exc()
            finally:
                loop.close()
                local_db.close()
                print(f"   线程 {threading.current_thread().ident}: 关闭数据库连接")
        
        thread = threading.Thread(target=run_sync, daemon=True)
        thread.start()
        thread.join()  # 等待线程完成
    
    sync_in_thread()
    
    print("\n✓ 测试完成")
    print("=" * 60)


if __name__ == "__main__":
    test_thread_safe_sync()
