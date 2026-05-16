"""
测试主窗口统计菜单集成
"""

import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow

def test_main_window_statistics_menu():
    """测试主窗口统计菜单"""
    app = QApplication(sys.argv)
    
    # 创建测试用户信息
    user_info = {
        'id': 1,
        'username': 'test_user',
        'real_name': '测试用户'
    }
    
    # 创建主窗口
    window = MainWindow(user_info)
    
    # 检查菜单栏
    menubar = window.menuBar()
    actions = menubar.actions()
    
    print("✓ 主窗口创建成功")
    print(f"✓ 菜单栏包含 {len(actions)} 个菜单")
    
    # 查找数据菜单
    data_menu = None
    for action in actions:
        if action.text() == "数据":
            data_menu = action.menu()
            break
    
    if data_menu:
        print("✓ 找到'数据'菜单")
        
        # 检查统计分析菜单项
        menu_actions = data_menu.actions()
        has_statistics = False
        for action in menu_actions:
            if action.text() == "统计分析":
                has_statistics = True
                print("✓ 找到'统计分析'菜单项")
                break
        
        if not has_statistics:
            print("✗ 未找到'统计分析'菜单项")
    else:
        print("✗ 未找到'数据'菜单")
    
    # 显示窗口
    window.show()
    print("\n主窗口已打开，请手动测试：")
    print("1. 点击菜单栏 -> 数据 -> 统计分析")
    print("2. 验证统计窗口是否正常打开")
    print("3. 关闭窗口退出测试")
    
    sys.exit(app.exec())

if __name__ == '__main__':
    test_main_window_statistics_menu()
