"""
Simple script to run preservation property tests on UNFIXED code

This script runs the preservation tests to verify that existing
camera functionality continues to work correctly.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_camera_manager_basic():
    """Test CameraManager basic operations"""
    print("=" * 60)
    print("Test 1: CameraManager Basic Operations")
    print("=" * 60)
    
    from utils.camera import CameraManager
    
    camera = CameraManager(camera_index=0)
    
    # Test open
    if not camera.open():
        print("✗ FAIL: Camera failed to open")
        return False
    print("✓ Camera opened successfully")
    
    # Test read
    success, frame = camera.read()
    if not success or frame is None:
        print("✗ FAIL: Failed to read frame")
        camera.release()
        return False
    print(f"✓ Frame read successfully: {frame.shape}")
    
    # Test release
    camera.release()
    if camera.is_opened():
        print("✗ FAIL: Camera still opened after release")
        return False
    print("✓ Camera released successfully")
    
    print("✅ PASS: CameraManager basic operations work\n")
    return True


def test_directshow_backend():
    """Test DirectShow backend usage"""
    print("=" * 60)
    print("Test 2: DirectShow Backend Usage")
    print("=" * 60)
    
    from utils.camera import CameraManager
    
    camera = CameraManager(camera_index=0)
    
    if not camera.open():
        print("✗ FAIL: Camera failed to open with DirectShow")
        return False
    print("✓ Camera opened with DirectShow backend")
    
    success, frame = camera.read()
    if not success:
        print("✗ FAIL: Failed to read frame with DirectShow")
        camera.release()
        return False
    print("✓ Frame read successfully with DirectShow")
    
    camera.release()
    print("✅ PASS: DirectShow backend works correctly\n")
    return True


def test_multiple_open_close():
    """Test multiple open/close cycles"""
    print("=" * 60)
    print("Test 3: Multiple Open/Close Cycles")
    print("=" * 60)
    
    from utils.camera import CameraManager
    import time
    
    for i in range(3):
        camera = CameraManager(camera_index=0)
        
        if not camera.open():
            print(f"✗ FAIL: Cycle {i+1} - Camera failed to open")
            return False
        
        success, frame = camera.read()
        if not success:
            print(f"✗ FAIL: Cycle {i+1} - Failed to read frame")
            camera.release()
            return False
        
        camera.release()
        print(f"✓ Cycle {i+1} completed successfully")
        
        time.sleep(0.1)
    
    print("✅ PASS: Multiple open/close cycles work\n")
    return True


def test_mediapipe_initialization():
    """Test MediaPipe detector initialization"""
    print("=" * 60)
    print("Test 4: MediaPipe Detector Initialization")
    print("=" * 60)
    
    from core.pose_detector import PoseDetector
    from core.focus_analyzer import FocusAnalyzer
    
    # Initialize detectors (may produce warnings - this is normal)
    print("Initializing PoseDetector...")
    pose_detector = PoseDetector()
    if pose_detector is None:
        print("✗ FAIL: PoseDetector failed to initialize")
        return False
    print("✓ PoseDetector initialized")
    
    print("Initializing FocusAnalyzer...")
    focus_analyzer = FocusAnalyzer()
    if focus_analyzer is None:
        print("✗ FAIL: FocusAnalyzer failed to initialize")
        return False
    print("✓ FocusAnalyzer initialized")
    
    # Cleanup
    pose_detector.close()
    
    print("✅ PASS: MediaPipe detectors initialize correctly")
    print("   (Warnings are normal and expected)\n")
    return True


def test_camera_hardware_access():
    """Test camera hardware access"""
    print("=" * 60)
    print("Test 5: Camera Hardware Access")
    print("=" * 60)
    
    from utils.camera import CameraManager
    
    camera = CameraManager(camera_index=0)
    
    if not camera.open():
        print("✗ FAIL: Camera hardware not accessible")
        return False
    print("✓ Camera hardware accessible")
    
    # Read multiple frames
    for i in range(5):
        success, frame = camera.read()
        if not success or frame is None:
            print(f"✗ FAIL: Frame {i+1} read failed")
            camera.release()
            return False
    print("✓ Successfully read 5 consecutive frames")
    
    camera.release()
    print("✅ PASS: Camera hardware access works\n")
    return True


def test_pose_detection():
    """Test pose detection functionality"""
    print("=" * 60)
    print("Test 6: Pose Detection Functionality")
    print("=" * 60)
    
    from utils.camera import CameraManager
    from core.pose_detector import PoseDetector
    
    camera = CameraManager(camera_index=0)
    if not camera.open():
        print("✗ FAIL: Camera failed to open")
        return False
    
    pose_detector = PoseDetector()
    
    success, frame = camera.read()
    if not success:
        print("✗ FAIL: Failed to read frame")
        pose_detector.close()
        camera.release()
        return False
    
    # Perform detection
    result = pose_detector.detect(frame)
    
    # Verify result structure
    required_keys = ['status', 'status_text', 'is_alert', 'pose_landmarks']
    for key in required_keys:
        if key not in result:
            print(f"✗ FAIL: Result missing key '{key}'")
            pose_detector.close()
            camera.release()
            return False
    
    print(f"✓ Detection completed: status={result['status']}")
    
    # Cleanup
    pose_detector.close()
    camera.release()
    
    print("✅ PASS: Pose detection works correctly\n")
    return True


def test_focus_analysis():
    """Test focus analysis functionality"""
    print("=" * 60)
    print("Test 7: Focus Analysis Functionality")
    print("=" * 60)
    
    from core.focus_analyzer import FocusAnalyzer
    
    focus_analyzer = FocusAnalyzer()
    
    # Simulate updates
    focus_analyzer.update('good')
    focus_analyzer.update('good')
    focus_analyzer.update('head_down')
    
    score = focus_analyzer.get_focus_score()
    
    if not isinstance(score, (int, float)):
        print("✗ FAIL: Focus score is not numeric")
        return False
    
    if not (0 <= score <= 100):
        print("✗ FAIL: Focus score out of range")
        return False
    
    print(f"✓ Focus score calculated: {score:.1f}")
    print("✅ PASS: Focus analysis works correctly\n")
    return True


def main():
    """Run all preservation tests"""
    print("\n" + "=" * 60)
    print("PRESERVATION PROPERTY TESTS")
    print("Testing on UNFIXED code - All tests should PASS")
    print("=" * 60 + "\n")
    
    tests = [
        ("CameraManager Basic Operations", test_camera_manager_basic),
        ("DirectShow Backend Usage", test_directshow_backend),
        ("Multiple Open/Close Cycles", test_multiple_open_close),
        ("MediaPipe Initialization", test_mediapipe_initialization),
        ("Camera Hardware Access", test_camera_hardware_access),
        ("Pose Detection", test_pose_detection),
        ("Focus Analysis", test_focus_analysis),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"✗ FAIL: {name} - Exception: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Total: {passed} passed, {failed} failed out of {len(results)} tests")
    print("=" * 60)
    
    if failed == 0:
        print("\n🎉 All preservation tests PASSED!")
        print("Existing camera functionality works correctly on unfixed code.")
        print("This baseline behavior will be preserved after implementing the fix.")
        return 0
    else:
        print(f"\n⚠ {failed} test(s) failed")
        print("Some baseline functionality may have issues.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
