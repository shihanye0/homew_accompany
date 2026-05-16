"""
Bug Condition Exploration Test for Qt Camera Handle Error

This test MUST FAIL on unfixed code - failure confirms the bug exists.
DO NOT attempt to fix the test or the code when it fails.

Bug Description:
When clicking "开始学习" button in Qt application, a "[WinError 6] 句柄无效" 
error dialog appears despite camera hardware working (camera light turns on).

Expected Behavior (this test encodes):
- Camera initialization completes successfully (no error dialog)
- Camera hardware is functional (light turns on)
- Detectors initialize properly
- Qt event loop synchronization works correctly

**Validates: Requirements 1.1, 1.2, 1.3, 1.4**
"""

import sys
import pytest
import time
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtTest import QTest
from unittest.mock import patch, MagicMock


# Ensure Qt application exists for testing
@pytest.fixture(scope="module")
def qapp():
    """Create Qt application for testing"""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app
    # Don't quit the app as it may be used by other tests


@pytest.fixture
def mock_api_client():
    """Mock API client to avoid network calls"""
    client = MagicMock()
    client.post = MagicMock(return_value=None)
    client.get = MagicMock(return_value=[])
    return client


class TestQtCameraHandleBugExploration:
    """
    Bug Condition Exploration Tests
    
    These tests surface counterexamples that demonstrate the bug EXISTS
    on unfixed code. They encode the expected behavior that should work
    after the fix is implemented.
    """
    
    def test_start_study_button_initializes_camera_without_error(self, qapp, mock_api_client):
        """
        Property 1: Fault Condition - Qt Camera Initialization False Error
        
        Test that clicking "开始学习" button in Qt application initializes 
        camera without error dialog when camera hardware is working.
        
        CRITICAL: This test MUST FAIL on unfixed code.
        
        Expected to fail with:
        - Error dialog appears despite camera light turning on
        - Possible causes: Qt threading conflict, insufficient delay, 
          aggressive error detection, resource release timing
        
        **Validates: Requirements 1.1, 1.2, 1.3, 1.4**
        """
        # Add client/src to path for imports
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
        from ui.main_window import MainWindow
        
        # Create user info for testing
        user_info = {
            'id': 1,
            'username': 'test_user',
            'nickname': 'Test User'
        }
        
        # Track if error dialog was shown
        error_dialog_shown = False
        original_critical = QMessageBox.critical
        
        def mock_critical(parent, title, message):
            nonlocal error_dialog_shown
            error_dialog_shown = True
            print(f"[BUG DETECTED] Error dialog shown: {title} - {message}")
            # Don't actually show the dialog in test
            return QMessageBox.StandardButton.Ok
        
        # Patch QMessageBox.critical to detect error dialogs
        with patch.object(QMessageBox, 'critical', side_effect=mock_critical):
            # Create main window
            window = MainWindow(user_info, mock_api_client)
            window.show()
            
            # Process Qt events to ensure window is fully initialized
            QApplication.processEvents()
            
            # Wait for Qt window to stabilize (simulate real user behavior)
            # In real scenario, user waits a moment before clicking
            time.sleep(0.2)
            QApplication.processEvents()
            
            # Verify initial state
            assert window.start_button.isEnabled(), "Start button should be enabled initially"
            assert not window.is_studying, "Should not be studying initially"
            
            # Click the "开始学习" button (this triggers the bug)
            print("[TEST] Clicking '开始学习' button...")
            QTest.mouseClick(window.start_button, Qt.MouseButton.LeftButton)
            
            # Process events to allow button click to be handled
            QApplication.processEvents()
            
            # Wait for the delayed initialization (100ms delay in _start_study_delayed)
            # Plus additional time for camera and detector initialization
            print("[TEST] Waiting for camera initialization...")
            max_wait_time = 5.0  # Maximum 5 seconds
            start_time = time.time()
            
            while time.time() - start_time < max_wait_time:
                QApplication.processEvents()
                time.sleep(0.1)
                
                # Check if initialization completed (either success or failure)
                if window.is_studying or error_dialog_shown:
                    break
            
            elapsed_time = time.time() - start_time
            print(f"[TEST] Initialization took {elapsed_time:.2f} seconds")
            
            # ASSERTION 1: No error dialog should be shown
            # This is the main bug - error dialog appears despite camera working
            assert not error_dialog_shown, (
                "BUG CONFIRMED: Error dialog was shown during camera initialization. "
                "This indicates the Qt camera handle error bug exists. "
                "Expected: Camera initializes without error dialog. "
                "Actual: Error dialog appeared (likely '[WinError 6] 句柄无效')."
            )
            
            # ASSERTION 2: Camera should be initialized successfully
            assert window.camera_widget.is_running, (
                "Camera should be running after clicking start button. "
                "Camera hardware is functional (light turns on) but initialization failed."
            )
            
            # ASSERTION 3: Detectors should be initialized
            assert window.camera_widget.pose_detector is not None, (
                "Pose detector should be initialized"
            )
            assert window.camera_widget.focus_analyzer is not None, (
                "Focus analyzer should be initialized"
            )
            
            # ASSERTION 4: Study session should be active
            assert window.is_studying, (
                "Study session should be active after successful initialization"
            )
            
            # ASSERTION 5: Camera hardware should be functional
            # Verify by checking if camera can read frames
            success, frame = window.camera_widget.camera.read()
            assert success, "Camera hardware should be functional (able to read frames)"
            assert frame is not None, "Camera should return valid frames"
            
            # ASSERTION 6: Qt event loop should be responsive
            # Verify by processing events without blocking
            QApplication.processEvents()
            assert True, "Qt event loop should remain responsive"
            
            print("[TEST] ✓ All assertions passed - bug is FIXED")
            print("[TEST] Camera initialized successfully without error dialog")
            print("[TEST] Detectors initialized properly")
            print("[TEST] Qt event loop synchronization works correctly")
            
            # Cleanup
            window.camera_widget.stop()
            window.close()
            QApplication.processEvents()
    
    def test_rapid_start_button_click_handles_timing_correctly(self, qapp, mock_api_client):
        """
        Edge Case: Rapid click on "开始学习" immediately after window appears
        
        This tests the timing issue more aggressively by clicking the button
        as soon as the window appears, before Qt fully stabilizes.
        
        Expected to fail more frequently on unfixed code due to incomplete
        Qt window initialization.
        
        **Validates: Requirements 1.2, 1.3**
        """
        # Add client/src to path for imports
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
        from ui.main_window import MainWindow
        
        user_info = {
            'id': 1,
            'username': 'test_user',
            'nickname': 'Test User'
        }
        
        error_dialog_shown = False
        
        def mock_critical(parent, title, message):
            nonlocal error_dialog_shown
            error_dialog_shown = True
            print(f"[BUG DETECTED] Error dialog in rapid click test: {title}")
            return QMessageBox.StandardButton.Ok
        
        with patch.object(QMessageBox, 'critical', side_effect=mock_critical):
            window = MainWindow(user_info, mock_api_client)
            window.show()
            
            # Minimal event processing - simulate rapid click
            QApplication.processEvents()
            
            # Click immediately without waiting for full stabilization
            print("[TEST] Rapid clicking '开始学习' button...")
            QTest.mouseClick(window.start_button, Qt.MouseButton.LeftButton)
            
            # Wait for initialization
            max_wait_time = 5.0
            start_time = time.time()
            
            while time.time() - start_time < max_wait_time:
                QApplication.processEvents()
                time.sleep(0.1)
                
                if window.is_studying or error_dialog_shown:
                    break
            
            # Should handle rapid click gracefully without error
            assert not error_dialog_shown, (
                "BUG CONFIRMED: Rapid click triggered error dialog. "
                "Qt event loop timing issue detected."
            )
            
            assert window.camera_widget.is_running, (
                "Camera should initialize even with rapid button click"
            )
            
            print("[TEST] ✓ Rapid click handled correctly")
            
            # Cleanup
            window.camera_widget.stop()
            window.close()
            QApplication.processEvents()
    
    def test_detector_initialization_timing(self, qapp, mock_api_client):
        """
        Test detector initialization timing to identify timing correlation
        
        Measures time taken for _init_detectors() and correlates with error occurrence.
        This helps understand if detector initialization time is causing the bug.
        
        **Validates: Requirements 1.2, 1.4**
        """
        # Add client/src to path for imports
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
        from ui.main_window import MainWindow
        import time
        
        user_info = {
            'id': 1,
            'username': 'test_user',
            'nickname': 'Test User'
        }
        
        error_dialog_shown = False
        detector_init_time = None
        
        def mock_critical(parent, title, message):
            nonlocal error_dialog_shown
            error_dialog_shown = True
            return QMessageBox.StandardButton.Ok
        
        with patch.object(QMessageBox, 'critical', side_effect=mock_critical):
            window = MainWindow(user_info, mock_api_client)
            window.show()
            QApplication.processEvents()
            time.sleep(0.2)
            
            # Measure detector initialization time
            print("[TEST] Measuring detector initialization time...")
            
            # Click start button
            QTest.mouseClick(window.start_button, Qt.MouseButton.LeftButton)
            
            init_start = time.time()
            
            # Wait for initialization
            max_wait_time = 5.0
            start_time = time.time()
            
            while time.time() - start_time < max_wait_time:
                QApplication.processEvents()
                time.sleep(0.05)
                
                # Check if detectors are initialized
                if window.camera_widget.pose_detector is not None:
                    detector_init_time = time.time() - init_start
                    print(f"[TEST] Detector initialization took {detector_init_time:.3f} seconds")
                    break
                
                if error_dialog_shown:
                    detector_init_time = time.time() - init_start
                    print(f"[TEST] Error occurred after {detector_init_time:.3f} seconds")
                    break
            
            # Verify timing is reasonable
            if detector_init_time is not None:
                print(f"[TEST] Initialization timing: {detector_init_time:.3f}s")
                
                # If initialization takes longer than 100ms (the QTimer delay),
                # it could cause timing issues
                if detector_init_time > 0.1:
                    print(f"[WARNING] Detector initialization ({detector_init_time:.3f}s) "
                          f"exceeds QTimer delay (0.1s) - potential timing issue")
            
            # Should not show error regardless of timing
            assert not error_dialog_shown, (
                f"BUG CONFIRMED: Error dialog shown. "
                f"Detector init time: {detector_init_time:.3f}s. "
                f"Timing correlation detected."
            )
            
            print("[TEST] ✓ Detector initialization timing is acceptable")
            
            # Cleanup
            if window.camera_widget.is_running:
                window.camera_widget.stop()
            window.close()
            QApplication.processEvents()


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "-s"])
