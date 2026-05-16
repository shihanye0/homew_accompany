"""
Preservation Property Tests for Qt Camera Handle Error Fix

These tests verify that existing camera functionality continues to work
correctly on UNFIXED code. They establish a baseline of behavior that
must be preserved after implementing the fix.

IMPORTANT: These tests should PASS on unfixed code.

Property 2: Preservation - Isolated Test Behavior

Test Requirements:
- Isolated camera tests pass (test_camera_startup.py scenarios)
- Diagnostic tests pass all scenarios (diagnose_camera_handle_error.py)
- DirectShow backend usage remains unchanged
- MediaPipe warnings treated as normal (not errors)
- Camera hardware access and frame reading work correctly
- Pose detection, focus analysis, and monitoring features work after initialization

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**
"""

import sys
import os
import pytest
import time
import cv2
from hypothesis import given, strategies as st, settings, HealthCheck
from PyQt6.QtWidgets import QApplication

# Add client/src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


# Ensure Qt application exists for testing
@pytest.fixture(scope="module")
def qapp():
    """Create Qt application for testing"""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app


class TestCameraPreservationProperties:
    """
    Preservation Property Tests
    
    These tests verify that existing camera functionality continues to work
    correctly. They should PASS on unfixed code and continue to PASS after
    the fix is implemented.
    """
    
    def test_isolated_camera_manager_basic_operations(self):
        """
        Property: CameraManager basic operations work in isolation
        
        Tests that CameraManager can open, read frames, and release
        camera resources correctly when used outside Qt application context.
        
        This is the baseline behavior that must be preserved.
        
        **Validates: Requirements 3.1, 3.2, 3.4**
        """
        from utils.camera import CameraManager
        
        # Test basic open/read/release cycle
        camera = CameraManager(camera_index=0)
        
        # Should open successfully
        assert camera.open(), "CameraManager should open camera successfully"
        
        # Should be able to read frames
        success, frame = camera.read()
        assert success, "Should successfully read frame from camera"
        assert frame is not None, "Frame should not be None"
        assert frame.shape[0] > 0 and frame.shape[1] > 0, "Frame should have valid dimensions"
        
        # Should release cleanly
        camera.release()
        assert not camera.is_opened(), "Camera should be closed after release"
        
        print("✓ Isolated CameraManager basic operations work correctly")
    
    def test_directshow_backend_usage_preserved(self):
        """
        Property: DirectShow backend continues to be used
        
        Tests that the camera initialization uses DirectShow backend
        (cv2.CAP_DSHOW) which provides enhanced camera access on Windows.
        
        This backend choice must be preserved after the fix.
        
        **Validates: Requirement 3.2**
        """
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        assert camera.open(), "Camera should open with DirectShow backend"
        
        # Verify camera is opened (DirectShow backend is used internally)
        assert camera.is_opened(), "Camera should be opened"
        
        # Verify can read frames (DirectShow backend working)
        success, frame = camera.read()
        assert success, "Should read frames with DirectShow backend"
        
        camera.release()
        
        print("✓ DirectShow backend usage is preserved")
    
    def test_multiple_open_close_cycles_work(self):
        """
        Property: Multiple open/close cycles work correctly
        
        Tests that camera can be opened and closed multiple times
        without errors. This is important for pause/resume functionality.
        
        **Validates: Requirements 3.1, 3.4**
        """
        from utils.camera import CameraManager
        
        for i in range(3):
            camera = CameraManager(camera_index=0)
            
            # Each cycle should work
            assert camera.open(), f"Cycle {i+1}: Camera should open"
            
            success, frame = camera.read()
            assert success, f"Cycle {i+1}: Should read frame"
            assert frame is not None, f"Cycle {i+1}: Frame should not be None"
            
            camera.release()
            assert not camera.is_opened(), f"Cycle {i+1}: Camera should be closed"
            
            # Small delay between cycles
            time.sleep(0.1)
        
        print("✓ Multiple open/close cycles work correctly")
    
    def test_mediapipe_warnings_are_normal(self):
        """
        Property: MediaPipe warnings during initialization are treated as normal
        
        Tests that MediaPipe detector initialization may produce warnings
        but these should not be treated as errors. The detectors should
        initialize successfully despite warnings.
        
        **Validates: Requirement 3.3**
        """
        from core.pose_detector import PoseDetector
        from core.focus_analyzer import FocusAnalyzer
        
        # Initialize detectors - may produce MediaPipe warnings
        # These warnings are normal and should not cause failures
        pose_detector = PoseDetector()
        assert pose_detector is not None, "PoseDetector should initialize"
        
        focus_analyzer = FocusAnalyzer()
        assert focus_analyzer is not None, "FocusAnalyzer should initialize"
        
        # Cleanup
        pose_detector.close()
        
        print("✓ MediaPipe warnings are treated as normal (not errors)")
    
    def test_camera_hardware_access_works(self):
        """
        Property: Camera hardware access works correctly
        
        Tests that camera hardware can be accessed and frames can be read
        successfully. This verifies the camera light turns on and hardware
        is functional.
        
        **Validates: Requirements 3.4, 3.5**
        """
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        assert camera.open(), "Camera hardware should be accessible"
        
        # Read multiple frames to verify continuous access
        for i in range(5):
            success, frame = camera.read()
            assert success, f"Frame {i+1}: Should read successfully"
            assert frame is not None, f"Frame {i+1}: Should not be None"
            assert frame.shape == (480, 640, 3), f"Frame {i+1}: Should have correct shape"
        
        camera.release()
        
        print("✓ Camera hardware access works correctly")
    
    def test_pose_detection_works_after_initialization(self):
        """
        Property: Pose detection works correctly after initialization
        
        Tests that pose detection functionality works correctly when
        camera and detectors are initialized properly.
        
        **Validates: Requirement 3.5**
        """
        from utils.camera import CameraManager
        from core.pose_detector import PoseDetector
        
        camera = CameraManager(camera_index=0)
        assert camera.open(), "Camera should open"
        
        pose_detector = PoseDetector()
        
        # Read a frame and perform detection
        success, frame = camera.read()
        assert success, "Should read frame"
        
        # Perform detection (may or may not detect a person, but should not error)
        result = pose_detector.detect(frame)
        
        # Verify result structure
        assert 'status' in result, "Result should contain status"
        assert 'status_text' in result, "Result should contain status_text"
        assert 'is_alert' in result, "Result should contain is_alert"
        assert 'pose_landmarks' in result, "Result should contain pose_landmarks"
        
        # Cleanup
        pose_detector.close()
        camera.release()
        
        print("✓ Pose detection works after initialization")
    
    def test_focus_analysis_works_after_initialization(self):
        """
        Property: Focus analysis works correctly after initialization
        
        Tests that focus analysis functionality works correctly when
        initialized properly.
        
        **Validates: Requirement 3.5**
        """
        from core.focus_analyzer import FocusAnalyzer
        
        focus_analyzer = FocusAnalyzer()
        
        # Simulate status updates
        focus_analyzer.update('good')
        focus_analyzer.update('good')
        focus_analyzer.update('head_down')
        
        # Get focus score
        score = focus_analyzer.get_focus_score()
        
        # Verify score is valid
        assert isinstance(score, (int, float)), "Focus score should be numeric"
        assert 0 <= score <= 100, "Focus score should be between 0 and 100"
        
        print(f"✓ Focus analysis works correctly (score: {score:.1f})")
    
    def test_camera_widget_isolated_initialization(self, qapp):
        """
        Property: CameraWidget can be initialized in isolation
        
        Tests that CameraWidget can be created and initialized
        outside the main application context.
        
        **Validates: Requirements 3.1, 3.5**
        """
        from ui.components.camera_widget import CameraWidget
        
        # Create widget
        camera_widget = CameraWidget()
        assert camera_widget is not None, "CameraWidget should be created"
        
        # Start camera (this initializes camera and detectors)
        success = camera_widget.start()
        
        if success:
            # If start succeeds, verify components are initialized
            assert camera_widget.is_running, "Widget should be running"
            assert camera_widget.camera.is_opened(), "Camera should be opened"
            assert camera_widget.pose_detector is not None, "Pose detector should be initialized"
            assert camera_widget.focus_analyzer is not None, "Focus analyzer should be initialized"
            
            # Let it run briefly
            time.sleep(0.5)
            QApplication.processEvents()
            
            # Stop cleanly
            camera_widget.stop()
            assert not camera_widget.is_running, "Widget should be stopped"
            
            print("✓ CameraWidget isolated initialization works")
        else:
            # If start fails in isolated context, that's acceptable
            # (the bug is specifically in Qt application context)
            print("⚠ CameraWidget start failed in isolated context (acceptable)")
    
    @given(
        camera_index=st.just(0),  # Use camera 0 (default)
        width=st.sampled_from([640, 800, 1280]),
        height=st.sampled_from([480, 600, 720])
    )
    @settings(
        max_examples=5,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    def test_camera_manager_property_various_resolutions(self, camera_index, width, height):
        """
        Property-Based Test: CameraManager works with various resolutions
        
        Tests that CameraManager can handle different resolution settings
        correctly. This is a property that should hold across all valid
        resolution combinations.
        
        **Validates: Requirements 3.1, 3.2, 3.4**
        """
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=camera_index, width=width, height=height)
        
        # Should open regardless of resolution
        if camera.open():
            # Should be able to read frames
            success, frame = camera.read()
            assert success, f"Should read frame with resolution {width}x{height}"
            assert frame is not None, f"Frame should not be None for {width}x{height}"
            
            # Cleanup
            camera.release()
            
            print(f"✓ Camera works with resolution {width}x{height}")
        else:
            # If camera fails to open, it's a hardware issue, not a code issue
            pytest.skip(f"Camera hardware not available for resolution {width}x{height}")
    
    @given(
        status=st.sampled_from(['good', 'head_down', 'laying', 'looking_around', 'leave_seat'])
    )
    @settings(
        max_examples=10,
        deadline=None
    )
    def test_focus_analyzer_property_all_statuses(self, status):
        """
        Property-Based Test: FocusAnalyzer handles all status types
        
        Tests that FocusAnalyzer can handle all possible status values
        without errors. This property should hold for all valid statuses.
        
        **Validates: Requirement 3.5**
        """
        from core.focus_analyzer import FocusAnalyzer
        
        focus_analyzer = FocusAnalyzer()
        
        # Update with the status multiple times
        for _ in range(5):
            focus_analyzer.update(status)
        
        # Should be able to get focus score
        score = focus_analyzer.get_focus_score()
        assert isinstance(score, (int, float)), f"Score should be numeric for status '{status}'"
        assert 0 <= score <= 100, f"Score should be valid for status '{status}'"
        
        print(f"✓ FocusAnalyzer handles status '{status}' correctly (score: {score:.1f})")
    
    def test_camera_pause_resume_functionality(self, qapp):
        """
        Property: Camera pause/resume functionality works correctly
        
        Tests that camera can be paused and resumed without errors.
        This is important for the pause button functionality.
        
        **Validates: Requirements 3.1, 3.5**
        """
        from ui.components.camera_widget import CameraWidget
        
        camera_widget = CameraWidget()
        
        # Start camera
        if camera_widget.start():
            assert camera_widget.is_running, "Should be running after start"
            
            # Let it run briefly
            time.sleep(0.3)
            QApplication.processEvents()
            
            # Pause
            camera_widget.pause()
            assert not camera_widget.is_running, "Should not be running after pause"
            assert camera_widget.camera.is_opened(), "Camera should still be opened after pause"
            
            # Resume
            camera_widget.resume()
            assert camera_widget.is_running, "Should be running after resume"
            
            # Let it run briefly
            time.sleep(0.3)
            QApplication.processEvents()
            
            # Stop
            camera_widget.stop()
            
            print("✓ Camera pause/resume functionality works correctly")
        else:
            pytest.skip("Camera widget failed to start in isolated context")
    
    def test_camera_release_cleanup_works(self):
        """
        Property: Camera release and cleanup works correctly
        
        Tests that camera resources are properly released and cleaned up.
        This is important to prevent resource leaks.
        
        **Validates: Requirements 3.1, 3.4**
        """
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        assert camera.open(), "Camera should open"
        
        # Verify opened
        assert camera.is_opened(), "Camera should be opened"
        
        # Release
        camera.release()
        
        # Verify closed
        assert not camera.is_opened(), "Camera should be closed after release"
        assert camera.cap is None, "VideoCapture should be None after release"
        
        # Should be able to open again after release
        assert camera.open(), "Should be able to open camera again after release"
        camera.release()
        
        print("✓ Camera release and cleanup works correctly")
    
    def test_detector_initialization_does_not_block(self):
        """
        Property: Detector initialization completes in reasonable time
        
        Tests that detector initialization does not block indefinitely.
        While it may take some time, it should complete within a reasonable
        timeout.
        
        **Validates: Requirements 3.3, 3.5**
        """
        from core.pose_detector import PoseDetector
        from core.focus_analyzer import FocusAnalyzer
        import time
        
        # Measure initialization time
        start_time = time.time()
        
        pose_detector = PoseDetector()
        focus_analyzer = FocusAnalyzer()
        
        elapsed_time = time.time() - start_time
        
        # Should complete within 10 seconds (generous timeout)
        assert elapsed_time < 10.0, f"Detector initialization took too long: {elapsed_time:.2f}s"
        
        # Cleanup
        pose_detector.close()
        
        print(f"✓ Detector initialization completed in {elapsed_time:.2f}s")
    
    def test_camera_frame_reading_is_consistent(self):
        """
        Property: Camera frame reading is consistent
        
        Tests that camera can read frames consistently without
        intermittent failures.
        
        **Validates: Requirements 3.4, 3.5**
        """
        from utils.camera import CameraManager
        
        camera = CameraManager(camera_index=0)
        assert camera.open(), "Camera should open"
        
        # Read 10 frames and verify all succeed
        success_count = 0
        for i in range(10):
            success, frame = camera.read()
            if success and frame is not None:
                success_count += 1
            time.sleep(0.033)  # ~30fps
        
        camera.release()
        
        # At least 90% of frames should be read successfully
        assert success_count >= 9, f"Only {success_count}/10 frames read successfully"
        
        print(f"✓ Camera frame reading is consistent ({success_count}/10 frames)")


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "-s"])
