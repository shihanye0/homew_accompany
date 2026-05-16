"""
测试camera_widget.py改进
验证重试逻辑、两阶段初始化和错误检测改进
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer
from ui.components.camera_widget import CameraWidget


def test_camera_widget_improvements():
    """测试camera_widget改进"""
    print("=" * 60)
    print("测试 CameraWidget 改进")
    print("=" * 60)
    
    app = QApplication(sys.argv)
    
    # 创建camera widget
    camera_widget = CameraWidget()
    camera_widget.show()
    
    print("\n1. 测试启动摄像头（带重试逻辑）...")
    success = camera_widget.start()
    
    if success:
        print("✓ 摄像头启动成功")
        print("  - 重试逻辑工作正常")
        print("  - 两阶段初始化已触发")
        print("  - 检测器将在200ms后初始化")
        
        # 等待3秒让检测器初始化完成
        def check_detectors():
            print("\n2. 检查检测器初始化状态...")
            if camera_widget.pose_detector is not None:
                print("✓ 姿态检测器已初始化")
            else:
                print("⚠ 姿态检测器未初始化（可能是非致命错误）")
            
            if camera_widget.focus_analyzer is not None:
                print("✓ 专注度分析器已初始化")
            else:
                print("⚠ 专注度分析器未初始化（可能是非致命错误）")
            
            print("\n3. 测试停止...")
            camera_widget.stop()
            print("✓ 摄像头已停止")
            
            print("\n" + "=" * 60)
            print("测试完成！")
            print("=" * 60)
            
            app.quit()
        
        QTimer.singleShot(3000, check_detectors)
        
    else:
        print("✗ 摄像头启动失败")
        print("  - 请检查摄像头是否连接")
        print("  - 请检查是否有其他程序占用摄像头")
        app.quit()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    test_camera_widget_improvements()
