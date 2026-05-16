"""
测试主窗口的摄像头初始化问题
"""

import sys
import os

# 减少日志输出
os.environ['GLOG_minloglevel'] = '3'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

sys.path.insert(0, 'src')

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

def test_camera_only():
    """只测试摄像头初始化"""
    print("测试摄像头初始化...")
    
    try:
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        if camera.open():
            print("[OK] 摄像头打开成功")
            
            success, frame = camera.read()
            if success and frame is not None:
                print(f"[OK] 读取帧成功: {frame.shape}")
            else:
                print("[FAIL] 读取帧失败")
            
            camera.release()
            print("[OK] 摄像头释放成功")
            return True
        else:
            print("[FAIL] 摄像头打开失败")
            return False
    except Exception as e:
        print(f"[FAIL] 摄像头测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_detector_only():
    """只测试检测器初始化"""
    print("\n测试检测器初始化...")
    
    try:
        from core.pose_detector import PoseDetector
        
        print("正在初始化 PoseDetector...")
        detector = PoseDetector()
        print("[OK] PoseDetector 初始化成功")
        return True
    except Exception as e:
        print(f"[FAIL] PoseDetector 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_main_window_init():
    """测试主窗口初始化"""
    print("\n测试主窗口初始化...")
    
    try:
        app = QApplication(sys.argv)
        
        from ui.main_window import MainWindow
        
        print("正在创建主窗口...")
        # 修复：使用正确的参数格式
        user_info = {
            'id': 1,
            'username': 'test',
            'nickname': '测试用户'
        }
        window = MainWindow(user_info=user_info, api_client=None)
        print("[OK] 主窗口创建成功")
        
        # 不显示窗口，只测试初始化
        # window.show()
        
        # 延迟关闭
        QTimer.singleShot(1000, app.quit)
        
        # 运行事件循环
        app.exec()
        
        print("[OK] 主窗口测试完成")
        return True
    except Exception as e:
        print(f"[FAIL] 主窗口初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("主窗口摄像头初始化测试")
    print("=" * 60)
    
    results = []
    
    # 测试1: 摄像头
    results.append(("摄像头", test_camera_only()))
    
    # 测试2: 检测器
    results.append(("检测器", test_detector_only()))
    
    # 测试3: 主窗口
    results.append(("主窗口", test_main_window_init()))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    for name, result in results:
        status = "[OK]" if result else "[FAIL]"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n[OK] 所有测试通过")
        return 0
    else:
        print("\n[FAIL] 部分测试失败")
        return 1

if __name__ == '__main__':
    sys.exit(main())
