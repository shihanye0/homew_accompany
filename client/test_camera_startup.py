"""
测试摄像头启动和检测器初始化
"""

import sys
import time
from PyQt6.QtWidgets import QApplication

# 添加 src 到路径
sys.path.insert(0, 'src')

def test_camera_startup():
    """测试摄像头启动流程"""
    print("=" * 60)
    print("摄像头启动测试")
    print("=" * 60)
    
    # 创建 Qt 应用
    app = QApplication(sys.argv)
    
    try:
        # 1. 测试摄像头管理器
        print("\n[1/4] 测试摄像头管理器...")
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        if camera.open():
            print("  ✓ 摄像头打开成功")
            
            # 测试读取帧
            success, frame = camera.read()
            if success and frame is not None:
                print(f"  ✓ 成功读取帧: {frame.shape}")
            else:
                print("  ✗ 读取帧失败")
                return False
            
            camera.release()
            print("  ✓ 摄像头释放成功")
        else:
            print("  ✗ 摄像头打开失败")
            return False
        
        # 2. 测试姿态检测器
        print("\n[2/4] 测试姿态检测器...")
        from core.pose_detector import PoseDetector
        
        pose_detector = PoseDetector()
        print("  ✓ 姿态检测器初始化成功")
        
        # 重新打开摄像头进行检测测试
        camera.open()
        success, frame = camera.read()
        
        if success:
            result = pose_detector.detect(frame)
            print(f"  ✓ 检测完成: 状态={result['status']}, 姿态={result['status_text']}")
        
        pose_detector.close()
        camera.release()
        print("  ✓ 姿态检测器关闭成功")
        
        # 3. 测试专注度分析器
        print("\n[3/4] 测试专注度分析器...")
        from core.focus_analyzer import FocusAnalyzer
        
        focus_analyzer = FocusAnalyzer()
        print("  ✓ 专注度分析器初始化成功")
        
        # 模拟几次更新
        focus_analyzer.update('good')
        focus_analyzer.update('good')
        focus_analyzer.update('head_down')
        
        score = focus_analyzer.get_focus_score()
        print(f"  ✓ 专注度计算成功: {score:.1f}")
        
        # 4. 测试摄像头组件
        print("\n[4/4] 测试摄像头组件...")
        from ui.components.camera_widget import CameraWidget
        
        camera_widget = CameraWidget()
        print("  ✓ 摄像头组件创建成功")
        
        if camera_widget.start():
            print("  ✓ 摄像头组件启动成功")
            
            # 等待几秒让检测运行
            print("  ⏳ 运行检测 3 秒...")
            time.sleep(3)
            
            camera_widget.stop()
            print("  ✓ 摄像头组件停止成功")
        else:
            print("  ✗ 摄像头组件启动失败")
            return False
        
        print("\n" + "=" * 60)
        print("✅ 所有测试通过！摄像头和检测器工作正常")
        print("=" * 60)
        print("\n💡 MediaPipe 的警告信息是正常的，不影响功能")
        print("   这些警告只是告诉你某些高级功能被禁用了")
        print("\n🎉 你可以正常使用系统了！")
        
        return True
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_camera_startup()
    sys.exit(0 if success else 1)
