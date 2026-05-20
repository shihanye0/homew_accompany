"""
简单的 MediaPipe 测试
"""

import sys
import os

# 设置环境变量来减少日志输出
os.environ['GLOG_minloglevel'] = '2'  # 只显示错误
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # 减少TensorFlow日志

sys.path.insert(0, 'src')

def test_imports():
    """测试导入"""
    print("测试导入...")
    try:
        import cv2
        print(f"[OK] OpenCV: {cv2.__version__}")
        
        import mediapipe as mp
        print(f"[OK] MediaPipe: {mp.__version__}")
        
        import numpy as np
        print(f"[OK] NumPy: {np.__version__}")
        
        return True
    except Exception as e:
        print(f"[FAIL] 导入失败: {e}")
        return False

def test_pose_simple():
    """测试简单的 Pose 初始化"""
    print("\n测试 Pose 初始化...")
    try:
        import mediapipe as mp
        
        pose = mp.solutions.pose.Pose(
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        print("[OK] Pose 初始化成功")
        pose.close()
        return True
    except Exception as e:
        print(f"[FAIL] Pose 初始化失败: {e}")
        return False

def test_camera_simple():
    """测试简单的摄像头"""
    print("\n测试摄像头...")
    try:
        import cv2
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("[FAIL] 摄像头打开失败")
            return False
        
        print("[OK] 摄像头打开成功")
        
        success, frame = cap.read()
        if not success:
            print("[FAIL] 读取帧失败")
            cap.release()
            return False
        
        print(f"[OK] 读取帧成功: {frame.shape}")
        cap.release()
        return True
    except Exception as e:
        print(f"[FAIL] 摄像头测试失败: {e}")
        return False

def test_pose_detector_init():
    """测试 PoseDetector 初始化"""
    print("\n测试 PoseDetector 初始化...")
    try:
        from core.pose_detector import PoseDetector
        
        detector = PoseDetector()
        print("[OK] PoseDetector 初始化成功")
        return True
    except Exception as e:
        print(f"[FAIL] PoseDetector 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 60)
    print("简单 MediaPipe 测试")
    print("=" * 60)
    
    results = []
    
    # 测试1: 导入
    results.append(test_imports())
    
    # 测试2: Pose
    results.append(test_pose_simple())
    
    # 测试3: 摄像头
    results.append(test_camera_simple())
    
    # 测试4: PoseDetector
    results.append(test_pose_detector_init())
    
    print("\n" + "=" * 60)
    if all(results):
        print("[OK] 所有测试通过")
        return 0
    else:
        print("[FAIL] 部分测试失败")
        return 1

if __name__ == '__main__':
    sys.exit(main())
