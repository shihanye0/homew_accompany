"""
快速诊断 MediaPipe 初始化问题
"""

import sys
import os

# 添加src到路径
sys.path.insert(0, 'src')

def test_mediapipe_import():
    """测试 MediaPipe 导入"""
    print("=" * 60)
    print("测试1: MediaPipe 导入")
    print("=" * 60)
    
    try:
        import mediapipe as mp
        print(f"✓ MediaPipe 导入成功")
        print(f"  版本: {mp.__version__}")
        return True
    except Exception as e:
        print(f"✗ MediaPipe 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_pose_init():
    """测试 Pose 初始化"""
    print("\n" + "=" * 60)
    print("测试2: Pose 初始化")
    print("=" * 60)
    
    try:
        import mediapipe as mp
        
        print("尝试初始化 Pose...")
        pose = mp.solutions.pose.Pose(
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        print("✓ Pose 初始化成功")
        pose.close()
        print("✓ Pose 关闭成功")
        return True
    except Exception as e:
        print(f"✗ Pose 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_face_mesh_init():
    """测试 FaceMesh 初始化"""
    print("\n" + "=" * 60)
    print("测试3: FaceMesh 初始化")
    print("=" * 60)
    
    try:
        import mediapipe as mp
        
        print("尝试初始化 FaceMesh...")
        face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        print("✓ FaceMesh 初始化成功")
        face_mesh.close()
        print("✓ FaceMesh 关闭成功")
        return True
    except Exception as e:
        print(f"✗ FaceMesh 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_hands_init():
    """测试 Hands 初始化"""
    print("\n" + "=" * 60)
    print("测试4: Hands 初始化")
    print("=" * 60)
    
    try:
        import mediapipe as mp
        
        print("尝试初始化 Hands...")
        hands = mp.solutions.hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        print("✓ Hands 初始化成功")
        hands.close()
        print("✓ Hands 关闭成功")
        return True
    except Exception as e:
        print(f"✗ Hands 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_pose_detector_class():
    """测试 PoseDetector 类"""
    print("\n" + "=" * 60)
    print("测试5: PoseDetector 类初始化")
    print("=" * 60)
    
    try:
        from core.pose_detector import PoseDetector
        
        print("尝试初始化 PoseDetector...")
        detector = PoseDetector()
        print("✓ PoseDetector 初始化成功")
        return True
    except Exception as e:
        print(f"✗ PoseDetector 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_with_camera():
    """测试配合摄像头使用"""
    print("\n" + "=" * 60)
    print("测试6: 配合摄像头使用")
    print("=" * 60)
    
    try:
        import cv2
        import mediapipe as mp
        
        # 打开摄像头
        print("打开摄像头...")
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("✗ 摄像头打开失败")
            return False
        print("✓ 摄像头打开成功")
        
        # 初始化 Pose
        print("初始化 Pose...")
        pose = mp.solutions.pose.Pose(
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        print("✓ Pose 初始化成功")
        
        # 读取一帧
        print("读取帧...")
        success, frame = cap.read()
        if not success:
            print("✗ 读取帧失败")
            cap.release()
            pose.close()
            return False
        print(f"✓ 读取帧成功: {frame.shape}")
        
        # 处理帧
        print("处理帧...")
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)
        print("✓ 帧处理成功")
        
        if results.pose_landmarks:
            print(f"✓ 检测到姿态关键点: {len(results.pose_landmarks.landmark)} 个")
        else:
            print("⚠ 未检测到姿态关键点（这是正常的，可能画面中没有人）")
        
        # 清理
        cap.release()
        pose.close()
        print("✓ 资源释放成功")
        
        return True
    except Exception as e:
        print(f"✗ 配合摄像头测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """运行所有测试"""
    print("MediaPipe 初始化问题诊断工具")
    print("=" * 60)
    
    results = []
    
    # 测试1: 导入
    results.append(("MediaPipe 导入", test_mediapipe_import()))
    
    # 测试2: Pose
    results.append(("Pose 初始化", test_pose_init()))
    
    # 测试3: FaceMesh
    results.append(("FaceMesh 初始化", test_face_mesh_init()))
    
    # 测试4: Hands
    results.append(("Hands 初始化", test_hands_init()))
    
    # 测试5: PoseDetector类
    results.append(("PoseDetector 类", test_pose_detector_class()))
    
    # 测试6: 配合摄像头
    results.append(("配合摄像头", test_with_camera()))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 所有测试通过！MediaPipe 工作正常")
    else:
        print("\n⚠ 部分测试失败")
        print("\n可能的解决方案：")
        print("1. 重新安装 MediaPipe:")
        print("   pip uninstall mediapipe")
        print("   pip install mediapipe==0.10.14")
        print("\n2. 检查是否有其他程序占用摄像头")
        print("\n3. 尝试重启计算机")
        print("\n4. 检查 Python 版本是否兼容（建议 3.8-3.11）")
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
