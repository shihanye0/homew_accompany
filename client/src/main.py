"""
客户端主程序入口
简化版：移除启动进度条，摄像头初始化在主窗口中进行
"""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

# 导入模块（使用绝对导入）
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.http_client import APIClient
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def main():
    """主函数"""
    import sys as _sys
    print("[main.py] ========== 开始初始化 ==========")
    print(f"[main.py] Python: {_sys.executable}")
    print(f"[main.py] Platform: {_sys.platform}")

    # 创建应用
    print("[main.py] 步骤1: 创建 QApplication...")
    app = QApplication(_sys.argv)
    app.setApplicationName("作业陪伴系统")
    print("[main.py] 步骤2: 应用名称设置完成")

    # 防止最后一个窗口关闭时应用退出（在主窗口显示前）
    app.setQuitOnLastWindowClosed(False)
    print("[main.py] 步骤3: 退出行为配置完成")

    # PyQt6 默认启用高DPI支持，无需手动设置

    # 创建API客户端（轻量，可立即创建）
    print("[main.py] 步骤4: 创建 APIClient...")
    api_client = APIClient(base_url="http://localhost:8000")
    print("[main.py] 步骤5: APIClient 创建完成")

    # 创建登录窗口
    print("[main.py] 步骤6: 创建 LoginWindow...")
    login_window = LoginWindow(api_client)
    print("[main.py] 步骤7: LoginWindow 创建完成")

    # 主窗口引用
    main_window_ref = [None]

    def on_login_success(user_info):
        """登录成功后的处理 - 直接创建主窗口，摄像头在主窗口中慢慢初始化"""
        print(f"[main.py] on_login_success 触发: {user_info}")

        # 立即关闭登录窗口
        login_window.close()

        # 创建主窗口（摄像头初始化在主窗口中进行，会有加载提示）
        print("[main.py] 正在创建主窗口...")
        main_window_ref[0] = MainWindow(user_info, api_client)
        print("[main.py] MainWindow 实例已创建")
        main_window_ref[0].show()
        print("[main.py] 主窗口已显示")

        # 恢复正常的退出行为
        app.setQuitOnLastWindowClosed(True)

    # 连接登录成功信号
    login_window.login_success.connect(on_login_success)

    # 显示登录窗口
    login_window.show()

    # 运行应用
    sys.exit(app.exec())


if __name__ == "__main__":
    main()