"""
测试自动同步功能
"""

import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PyQt6.QtWidgets import QApplication
from api.http_client import APIClient
from ui.main_window import MainWindow


def test_auto_sync():
    """测试自动同步功能"""
    
    print("=" * 60)
    print("测试自动同步功能")
    print("=" * 60)
    
    # 创建应用
    app = QApplication(sys.argv)
    
    # 创建API客户端
    api_client = APIClient(base_url="http://localhost:8000")
    
    # 模拟登录
    print("\n1. 模拟登录...")
    # 这里需要真实的用户名和密码
    username = input("请输入用户名: ")
    password = input("请输入密码: ")
    
    success = api_client.login(username, password)
    if not success:
        print("✗ 登录失败")
        return
    
    print("✓ 登录成功")
    
    # 获取用户信息
    user_info = api_client.get_current_user()
    if not user_info:
        print("✗ 获取用户信息失败")
        return
    
    print(f"✓ 用户信息: {user_info}")
    
    # 创建主窗口
    print("\n2. 创建主窗口...")
    window = MainWindow(user_info, api_client)
    
    # 检查数据同步管理器
    if window.data_sync_manager:
        print("✓ 数据同步管理器已初始化")
        
        # 检查同步状态
        status = window.data_sync_manager.get_sync_status()
        print(f"\n3. 同步状态:")
        print(f"   - 网络可用: {status['network_available']}")
        print(f"   - 未同步会话: {status['unsynced_data']['sessions']}")
        print(f"   - 未同步事件: {status['unsynced_data']['events']}")
        print(f"   - 未同步专注度: {status['unsynced_data']['focus_records']}")
        print(f"   - 总计未同步: {status['unsynced_data']['total']}")
    else:
        print("✗ 数据同步管理器未初始化")
        return
    
    # 显示窗口
    print("\n4. 显示主窗口...")
    print("   - 自动同步定时器: 每5分钟")
    print("   - 同步状态更新: 每10秒")
    print("   - 可以点击'同步数据'按钮手动同步")
    print("   - 会话结束时会自动同步")
    
    window.show()
    
    print("\n✓ 测试完成，窗口已显示")
    print("=" * 60)
    
    # 运行应用
    sys.exit(app.exec())


if __name__ == "__main__":
    test_auto_sync()
