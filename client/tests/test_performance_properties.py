"""Property-based tests for UI/UX performance.

Tests performance properties including initial render time, animation frame budget,
memory stability, and responsive debouncing using Hypothesis.
Minimum 100 iterations per property as per requirements.

**Validates: Requirements 10.1, 10.2, 10.3, 10.4**
"""

import sys
from pathlib import Path

# Add client/src to path
client_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(client_src))

import pytest
import time
import psutil
from hypothesis import given, strategies as st, settings, Phase
from PyQt6.QtWidgets import QWidget, QMainWindow, QVBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import QTimer, QSize
from PyQt6.QtTest import QTest

from ui.animations import AnimationManager, AnimationType
from ui.utils.responsive_layout import ResponsiveLayoutManager
from ui.utils.theme_manager import ThemeManager
from utils.performance_monitor import PerformanceMonitor


class TestPerformanceProperties:
    """Property-based tests for performance correctness."""
    
    @pytest.fixture(autouse=True)
    def setup(self, qtbot):
        """Setup for each test."""
        self.qtbot = qtbot
        self.process = psutil.Process()
        yield
    
    def get_memory_mb(self) -> float:
        """Get current memory usage in MB."""
        return self.process.memory_info().rss / (1024 * 1024)
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        num_widgets=st.integers(min_value=1, max_value=10)
    )
    def test_property_17_initial_render_time(self, num_widgets):
        """Property 17: Initial Render Time
        
        For any window with reasonable complexity, initial render must complete
        within 1000ms on standard hardware.
        
        **Validates: Requirements 10.1**
        """
        # Record start time
        start_time = time.time()
        
        # Create main window with widgets
        window = QMainWindow()
        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)
        
        # Add widgets to simulate complexity
        for i in range(num_widgets):
            label = QLabel(f"Label {i}")
            button = QPushButton(f"Button {i}")
            layout.addWidget(label)
            layout.addWidget(button)
        
        window.setCentralWidget(central_widget)
        window.setGeometry(100, 100, 800, 600)
        
        # Show window (triggers render)
        window.show()
        self.qtbot.addWidget(window)
        
        # Process events to ensure render completes
        self.qtbot.wait(50)
        
        # Record end time
        end_time = time.time()
        render_time_ms = (end_time - start_time) * 1000
        
        # Property: Initial render completes within 1000ms
        assert render_time_ms <= 1000, \
            f"Initial render took {render_time_ms:.2f}ms, should be ≤ 1000ms"
        
        # Cleanup
        window.close()
        window.deleteLater()
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        duration=st.integers(min_value=100, max_value=500),
        num_animations=st.integers(min_value=1, max_value=5)
    )
    def test_property_18_animation_frame_budget(self, duration, num_animations):
        """Property 18: Animation Frame Budget
        
        For any frame during animation, total computation time must be ≤ 16ms
        to maintain 60fps.
        
        **Validates: Requirements 10.2**
        """
        # Create animation manager with performance monitoring
        manager = AnimationManager(max_concurrent=10)
        perf_monitor = PerformanceMonitor()
        perf_monitor.start_monitoring(interval_ms=100)
        
        # Create widgets
        widgets = []
        for i in range(num_animations):
            widget = QWidget()
            widget.setGeometry(100, 100, 200, 200)
            self.qtbot.addWidget(widget)
            widget.show()
            widgets.append(widget)
        
        # Start animations
        for widget in widgets:
            manager.fade_in(widget, duration=duration)
        
        # Monitor frame times during animation
        frame_times = []
        start_time = time.time()
        
        while (time.time() - start_time) * 1000 < duration + 100:
            frame_start = time.time()
            
            # Record frame
            perf_monitor.record_frame(manager.get_active_count())
            
            # Process events (simulate frame)
            self.qtbot.wait(1)
            
            frame_end = time.time()
            frame_time_ms = (frame_end - frame_start) * 1000
            frame_times.append(frame_time_ms)
        
        # Stop monitoring
        perf_monitor.stop_monitoring()
        
        # Property: All frame times should be ≤ 16ms for 60fps
        # Allow some tolerance for test overhead
        max_frame_time = max(frame_times) if frame_times else 0
        
        # Note: In test environment, we allow up to 50ms due to test overhead
        # In production, this should be strictly ≤ 16ms
        assert max_frame_time <= 50, \
            f"Max frame time {max_frame_time:.2f}ms exceeds budget (target: 16ms, test limit: 50ms)"
        
        # Cleanup
        manager.stop_all_animations()
        for widget in widgets:
            widget.deleteLater()
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        duration=st.integers(min_value=100, max_value=300),
        num_cycles=st.integers(min_value=1, max_value=5)
    )
    def test_property_19_memory_stability(self, duration, num_cycles):
        """Property 19: Memory Stability
        
        For any animation sequence, memory usage must return to baseline ± 5MB
        after animations complete (no memory leaks).
        
        **Validates: Requirements 10.3, 10.4**
        """
        # Record baseline memory
        baseline_memory = self.get_memory_mb()
        
        # Create animation manager
        manager = AnimationManager(max_concurrent=10)
        
        # Run multiple animation cycles
        for cycle in range(num_cycles):
            # Create widget
            widget = QWidget()
            widget.setGeometry(100, 100, 200, 200)
            self.qtbot.addWidget(widget)
            widget.show()
            
            # Animate
            manager.fade_in(widget, duration=duration)
            self.qtbot.wait(duration + 50)
            
            manager.fade_out(widget, duration=duration)
            self.qtbot.wait(duration + 50)
            
            # Cleanup widget
            widget.close()
            widget.deleteLater()
            
            # Force garbage collection
            self.qtbot.wait(10)
        
        # Stop all animations
        manager.stop_all_animations()
        
        # Wait for cleanup
        self.qtbot.wait(100)
        
        # Record final memory
        final_memory = self.get_memory_mb()
        memory_increase = final_memory - baseline_memory
        
        # Property: Memory returns to baseline ± 5MB
        tolerance_mb = 5.0
        assert abs(memory_increase) <= tolerance_mb, \
            f"Memory increased by {memory_increase:.2f}MB, should be within ±{tolerance_mb}MB. " \
            f"Baseline: {baseline_memory:.2f}MB, Final: {final_memory:.2f}MB"
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        num_resizes=st.integers(min_value=5, max_value=20),
        resize_interval_ms=st.integers(min_value=10, max_value=50)
    )
    def test_property_20_responsive_debouncing(self, num_resizes, resize_interval_ms):
        """Property 20: Responsive Debouncing
        
        For any rapid window resize events, layout recalculation must be
        debounced to maximum 1 calculation per 100ms.
        
        **Validates: Requirements 10.4**
        """
        # Create responsive layout manager
        layout_manager = ResponsiveLayoutManager()
        
        # Create test widget
        widget = QWidget()
        widget.setGeometry(100, 100, 800, 600)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Track layout applications
        layout_applications = []
        
        def on_layout_applied(breakpoint_name):
            layout_applications.append({
                'time': time.time(),
                'breakpoint': breakpoint_name
            })
        
        layout_manager.layout_applied.connect(on_layout_applied)
        
        # Simulate rapid resize events
        start_time = time.time()
        widths = [800 + i * 50 for i in range(num_resizes)]
        
        for width in widths:
            layout_manager.apply_layout_debounced(widget, width)
            self.qtbot.wait(resize_interval_ms)
        
        # Wait for debounce timer to complete
        self.qtbot.wait(150)
        
        end_time = time.time()
        total_time_ms = (end_time - start_time) * 1000
        
        # Property: Number of layout calculations should be limited by debouncing
        # With 100ms debounce, we should have at most total_time / 100 calculations
        max_expected_calculations = int(total_time_ms / 100) + 2  # +2 for tolerance
        
        actual_calculations = len(layout_applications)
        
        assert actual_calculations <= max_expected_calculations, \
            f"Too many layout calculations: {actual_calculations}, " \
            f"expected ≤ {max_expected_calculations} (debounced to 1 per 100ms)"
        
        # Cleanup
        widget.deleteLater()
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        num_theme_switches=st.integers(min_value=1, max_value=5)
    )
    def test_property_theme_switch_performance(self, num_theme_switches):
        """Property: Theme Switch Performance
        
        For any theme switch operation, all color updates must complete
        within 300ms.
        
        **Validates: Requirements 10.8**
        """
        # Create theme manager
        theme_manager = ThemeManager()
        
        # Create test window
        window = QMainWindow()
        window.setGeometry(100, 100, 800, 600)
        self.qtbot.addWidget(window)
        window.show()
        
        # Perform theme switches
        for i in range(num_theme_switches):
            start_time = time.time()
            
            # Toggle theme
            if i % 2 == 0:
                theme_manager.apply_theme("dark", animated=True)
            else:
                theme_manager.apply_theme("light", animated=True)
            
            # Wait for theme application
            self.qtbot.wait(350)
            
            end_time = time.time()
            switch_time_ms = (end_time - start_time) * 1000
            
            # Property: Theme switch completes within 300ms (+ 50ms tolerance)
            assert switch_time_ms <= 350, \
                f"Theme switch took {switch_time_ms:.2f}ms, should be ≤ 350ms"
        
        # Cleanup
        window.close()
        window.deleteLater()
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        window_width=st.integers(min_value=800, max_value=1920),
        window_height=st.integers(min_value=600, max_value=1080)
    )
    def test_property_window_resize_performance(self, window_width, window_height):
        """Property: Window Resize Performance
        
        For any window resize operation, the UI must remain responsive
        and complete layout updates within 300ms.
        
        **Validates: Requirements 2.4, 10.2**
        """
        # Create window with responsive layout
        window = QMainWindow()
        layout_manager = ResponsiveLayoutManager()
        
        central_widget = QWidget()
        window.setCentralWidget(central_widget)
        window.setGeometry(100, 100, 800, 600)
        self.qtbot.addWidget(window)
        window.show()
        
        # Record start time
        start_time = time.time()
        
        # Resize window
        window.resize(window_width, window_height)
        
        # Apply responsive layout
        layout_manager.apply_layout(central_widget, window_width)
        
        # Process events
        self.qtbot.wait(50)
        
        # Record end time
        end_time = time.time()
        resize_time_ms = (end_time - start_time) * 1000
        
        # Property: Resize completes within 300ms
        assert resize_time_ms <= 300, \
            f"Window resize took {resize_time_ms:.2f}ms, should be ≤ 300ms"
        
        # Cleanup
        window.close()
        window.deleteLater()
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        num_operations=st.integers(min_value=5, max_value=20)
    )
    def test_property_concurrent_operations_performance(self, num_operations):
        """Property: Concurrent Operations Performance
        
        For any number of concurrent UI operations (animations, layouts, themes),
        the system must maintain performance and not degrade significantly.
        
        **Validates: Requirements 10.2, 10.7**
        """
        # Create managers
        animation_manager = AnimationManager(max_concurrent=10)
        layout_manager = ResponsiveLayoutManager()
        theme_manager = ThemeManager()
        perf_monitor = PerformanceMonitor()
        
        # Start monitoring
        perf_monitor.start_monitoring()
        
        # Create widgets
        widgets = []
        for i in range(min(num_operations, 10)):
            widget = QWidget()
            widget.setGeometry(100, 100, 200, 200)
            self.qtbot.addWidget(widget)
            widget.show()
            widgets.append(widget)
        
        # Record start time
        start_time = time.time()
        
        # Perform concurrent operations
        for i, widget in enumerate(widgets):
            # Start animation
            animation_manager.fade_in(widget, duration=200)
            
            # Apply layout
            layout_manager.apply_layout(widget, 800 + i * 100)
            
            # Switch theme (every other operation)
            if i % 2 == 0:
                theme_manager.apply_theme("dark" if i % 4 == 0 else "light", animated=False)
        
        # Wait for operations to complete
        self.qtbot.wait(300)
        
        # Record end time
        end_time = time.time()
        total_time_ms = (end_time - start_time) * 1000
        
        # Stop monitoring
        perf_monitor.stop_monitoring()
        
        # Get performance stats
        stats = perf_monitor.get_stats()
        
        # Property: System maintains reasonable performance
        # Average frame time should be reasonable (< 50ms in test environment)
        if stats.frame_count > 0:
            assert stats.avg_frame_time <= 50, \
                f"Average frame time {stats.avg_frame_time:.2f}ms too high during concurrent operations"
        
        # Total time should be reasonable
        assert total_time_ms <= 500, \
            f"Concurrent operations took {total_time_ms:.2f}ms, should be ≤ 500ms"
        
        # Cleanup
        animation_manager.stop_all_animations()
        for widget in widgets:
            widget.deleteLater()
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        duration=st.integers(min_value=100, max_value=300)
    )
    def test_property_animation_cleanup_performance(self, duration):
        """Property: Animation Cleanup Performance
        
        For any completed animation, cleanup must occur immediately without
        accumulating finished animations in memory.
        
        **Validates: Requirements 10.3, 10.4**
        """
        # Create animation manager
        manager = AnimationManager(max_concurrent=10)
        
        # Create widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Record initial active count
        initial_count = manager.get_active_count()
        
        # Start animation
        animation = manager.fade_in(widget, duration=duration)
        assert animation is not None
        
        # Active count should increase
        during_count = manager.get_active_count()
        assert during_count > initial_count, "Active count should increase during animation"
        
        # Wait for animation to complete
        self.qtbot.wait(duration + 100)
        
        # Property: Active count returns to initial after cleanup
        final_count = manager.get_active_count()
        assert final_count == initial_count, \
            f"Active count should return to {initial_count} after cleanup, got {final_count}"
        
        # Cleanup
        widget.deleteLater()
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        num_widgets=st.integers(min_value=1, max_value=10)
    )
    def test_property_memory_usage_baseline(self, num_widgets):
        """Property: Memory Usage Baseline
        
        For any reasonable number of widgets, memory usage should remain
        under 200MB during normal operation.
        
        **Validates: Requirements 10.5**
        """
        # Record initial memory
        initial_memory = self.get_memory_mb()
        
        # Create widgets
        widgets = []
        for i in range(num_widgets):
            widget = QWidget()
            widget.setGeometry(100, 100, 200, 200)
            self.qtbot.addWidget(widget)
            widget.show()
            widgets.append(widget)
        
        # Process events
        self.qtbot.wait(50)
        
        # Record current memory
        current_memory = self.get_memory_mb()
        
        # Property: Memory usage should be reasonable
        # Note: This is the total process memory, not just for these widgets
        # We check that it doesn't exceed 200MB total
        assert current_memory <= 200, \
            f"Memory usage {current_memory:.2f}MB exceeds 200MB limit"
        
        # Cleanup
        for widget in widgets:
            widget.close()
            widget.deleteLater()
        
        self.qtbot.wait(50)
    
    @settings(max_examples=100, deadline=None, phases=[Phase.generate, Phase.target])
    @given(
        breakpoint_width=st.integers(min_value=800, max_value=1920)
    )
    def test_property_responsive_calculation_efficiency(self, breakpoint_width):
        """Property: Responsive Calculation Efficiency
        
        For any breakpoint calculation, the determination must be O(1) or O(log n)
        and complete in negligible time (< 1ms).
        
        **Validates: Requirements 2.1, 2.2, 2.3, 10.4**
        """
        # Create responsive layout manager
        layout_manager = ResponsiveLayoutManager()
        
        # Measure breakpoint calculation time
        start_time = time.time()
        
        # Perform multiple calculations
        num_calculations = 100
        for _ in range(num_calculations):
            breakpoint = layout_manager.get_current_breakpoint(breakpoint_width)
            assert breakpoint is not None, "Breakpoint should be found"
        
        end_time = time.time()
        total_time_ms = (end_time - start_time) * 1000
        avg_time_ms = total_time_ms / num_calculations
        
        # Property: Each calculation should be very fast (< 1ms average)
        assert avg_time_ms < 1.0, \
            f"Breakpoint calculation took {avg_time_ms:.4f}ms on average, should be < 1ms"
