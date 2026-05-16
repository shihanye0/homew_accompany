"""
测试设置窗口
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PyQt6.QtWidgets import QApplication
from ui.settings_window import SettingsWindow


def test_settings_window():
    """测试设置窗口"""
    print("=" * 60)
    print("设置窗口测试")
    print("=" * 60)
    
    app = QApplication(sys.argv)
    
    # 测试用户信息
    test_user = {
        'id': 1,
        'username': '测试用户',
        'email': 'test@example.com'
    }
    
    print("\n创建设置窗口...")
    window = SettingsWindow(test_user)
    
    # 连接信号
    def on_settings_changed(settings):
        print("\n设置已更新:")
        print(f"  检测灵敏度: {settings.get('detection_sensitivity')}%")
        print(f"  专注度阈值: {settings.get('focus_threshold')}%")
        print(f"  语音提醒: {'启用' if settings.get('voice_enabled') else '禁用'}")
        print(f"  服务器地址: {settings.get('server_url')}")
        print(f"  主题: {settings.get('theme')}")
    
    window.settings_changed.connect(on_settings_changed)
    
    print("✓ 设置窗口创建成功")
    print("\n请在窗口中测试以下功能:")
    print("  1. 切换不同的标签页")
    print("  2. 调整各种设置参数")
    print("  3. 测试摄像头")
    print("  4. 测试服务器连接")
    print("  5. 保存设置")
    print("  6. 恢复默认设置")
    print("\n" + "=" * 60)
    
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    test_settings_window()
