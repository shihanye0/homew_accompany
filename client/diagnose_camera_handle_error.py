"""
诊断摄像头句柄错误的详细脚本
"""

import sys
import cv2
import time

def test_camera_basic():
    """测试基础摄像头打开"""
    print("=" * 60)
    print("测试1: 基础摄像头打开（无DirectShow）")
    print("=" * 60)
    
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        print("✓ 摄像头打开成功（无DirectShow）")
        success, frame = cap.read()
        if success:
            print(f"✓ 读取帧成功: {frame.shape}")
        else:
            print("✗ 读取帧失败")
        cap.release()
        print("✓ 摄像头释放成功")
        return True
    else:
        print("✗ 摄像头打开失败（无DirectShow）")
        return False

def test_camera_dshow():
    """测试DirectShow后端"""
    print("\n" + "=" * 60)
    print("测试2: DirectShow后端摄像头打开")
    print("=" * 60)
    
    try:
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if cap.isOpened():
            print("✓ 摄像头打开成功（DirectShow）")
            success, frame = cap.read()
            if success:
                print(f"✓ 读取帧成功: {frame.shape}")
            else:
                print("✗ 读取帧失败")
            cap.release()
            print("✓ 摄像头释放成功")
            return True
        else:
            print("✗ 摄像头打开失败（DirectShow）")
            return False
    except Exception as e:
        print(f"✗ DirectShow测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_camera_manager():
    """测试CameraManager类"""
    print("\n" + "=" * 60)
    print("测试3: CameraManager类")
    print("=" * 60)
    
    sys.path.insert(0, 'src')
    
    try:
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        print("✓ CameraManager实例创建成功")
        
        if camera.open():
            print("✓ CameraManager.open()成功")
            
            success, frame = camera.read()
            if success and frame is not None:
                print(f"✓ CameraManager.read()成功: {frame.shape}")
            else:
                print("✗ CameraManager.read()失败")
            
            camera.release()
            print("✓ CameraManager.release()成功")
            return True
        else:
            print("✗ CameraManager.open()失败")
            return False
            
    except Exception as e:
        print(f"✗ CameraManager测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_multiple_open_close():
    """测试多次打开关闭"""
    print("\n" + "=" * 60)
    print("测试4: 多次打开关闭摄像头")
    print("=" * 60)
    
    sys.path.insert(0, 'src')
    
    try:
        from utils.camera import CameraManager
        
        for i in range(3):
            print(f"\n第 {i+1} 次测试:")
            camera = CameraManager(camera_index=0)
            
            if camera.open():
                print(f"  ✓ 第{i+1}次打开成功")
                time.sleep(0.5)  # 等待一下
                
                success, frame = camera.read()
                if success:
                    print(f"  ✓ 第{i+1}次读取成功")
                else:
                    print(f"  ✗ 第{i+1}次读取失败")
                
                camera.release()
                print(f"  ✓ 第{i+1}次释放成功")
                time.sleep(0.5)  # 等待一下再进行下一次
            else:
                print(f"  ✗ 第{i+1}次打开失败")
                return False
        
        print("\n✓ 多次打开关闭测试通过")
        return True
        
    except Exception as e:
        print(f"\n✗ 多次打开关闭测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_with_qt():
    """测试在Qt环境中"""
    print("\n" + "=" * 60)
    print("测试5: Qt环境中的摄像头")
    print("=" * 60)
    
    try:
        from PyQt6.QtWidgets import QApplication
        app = QApplication(sys.argv)
        
        sys.path.insert(0, 'src')
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        
        if camera.open():
            print("✓ Qt环境中摄像头打开成功")
            
            success, frame = camera.read()
            if success:
                print(f"✓ Qt环境中读取帧成功: {frame.shape}")
            else:
                print("✗ Qt环境中读取帧失败")
            
            camera.release()
            print("✓ Qt环境中摄像头释放成功")
            return True
        else:
            print("✗ Qt环境中摄像头打开失败")
            return False
            
    except Exception as e:
        print(f"✗ Qt环境测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """运行所有测试"""
    print("摄像头句柄错误诊断工具")
    print("=" * 60)
    
    results = []
    
    # 测试1: 基础打开
    results.append(("基础摄像头打开", test_camera_basic()))
    
    # 测试2: DirectShow
    results.append(("DirectShow后端", test_camera_dshow()))
    
    # 测试3: CameraManager
    results.append(("CameraManager类", test_camera_manager()))
    
    # 测试4: 多次打开关闭
    results.append(("多次打开关闭", test_multiple_open_close()))
    
    # 测试5: Qt环境
    results.append(("Qt环境", test_with_qt()))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 所有测试通过！摄像头工作正常")
        print("\n如果实际运行时还有问题，可能是：")
        print("1. 其他程序占用了摄像头")
        print("2. 权限问题")
        print("3. Qt事件循环的时序问题")
    else:
        print("\n⚠ 部分测试失败，请查看上面的详细信息")
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
