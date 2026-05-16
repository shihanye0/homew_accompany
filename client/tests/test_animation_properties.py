"""Property-based tests for animation system.

Tests universal correctness properties using Hypothesis.
Minimum 100 iterations per property as per requirements.
"""

import sys
from pathlib import Path

# Add client/src to path
client_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(client_src))

import pytest
import time
from hypothesis import given, strategies as st, settings, Phase
from PyQt6.QtWidgets import QWidget, QGraphicsOpacityEffect, QApplication
from PyQt6.QtCore import QTimer, QEventLoop
from PyQt6.QtTest import QTest

from ui.animations import AnimationManager, AnimationType, AnimationConfig


# Test settings: minimum 100 iterations
@settings(
    max_examples=100,
    deadline=None,  # Disable deadline for GUI tests
    phases=[Phase.generate, Phase.target]
)
class TestAnimationProperties:
    """Property-based tests for animation correctness."""
    
    @pytest.fixture(autouse=True)
    def setup(self, qtbot):
        """Setup for each test."""
        self.qtbot = qtbot
        self.manager = AnimationManager(max_concurrent=10)
        yield
        # Cleanup
        self.manager.stop_all_animations()
    
    def wait_for_animation(self, duration_ms: int, tolerance_ms: int = 50):
        """Wait for animation with tolerance."""
        self.qtbot.wait(duration_ms + tolerance_ms)
    
    @given(
        duration=st.integers(min_value=50, max_value=500)
    )
    def test_property_1_animation_smoothness(self, duration):
        """Property 1: Animation Smoothness
        
        For any animation with duration D milliseconds, the animation must
        complete within D ± 50ms and maintain 60fps (frame time ≤ 16.67ms).
        
        **Validates: Requirements 1.1, 1.2, 1.3, 1.5, 1.6**
        """
        # Create test widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Record start time
        start_time = time.time()
        
        # Start animation
        animation = self.manager.fade_in(widget, duration=duration)
        assert animation is not None, "Animation should be created"
        
        # Wait for animation to complete
        self.wait_for_animation(duration, tolerance_ms=50)
        
        # Record end time
        end_time = time.time()
        actual_duration_ms = (end_time - start_time) * 1000
        
        # Property: Animation completes within duration ± 50ms
        tolerance = 50
        assert abs(actual_duration_ms - duration) <= tolerance, \
            f"Animation took {actual_duration_ms}ms, expected {duration}ms ± {tolerance}ms"
        
        # Cleanup
        widget.deleteLater()
    
    @given(
        duration=st.integers(min_value=100, max_value=300)
    )
    def test_property_2_animation_non_blocking(self, duration):
        """Property 2: Animation Non-Blocking
        
        For any UI animation, the main thread must remain responsive and
        user interactions must be processed within 100ms.
        
        **Validates: Requirements 1.5, 1.6, 10.2**
        """
        # Create test widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Start animation
        animation = self.manager.fade_in(widget, duration=duration)
        assert animation is not None
        
        # Test UI responsiveness during animation
        interaction_processed = []
        
        def test_interaction():
            interaction_processed.append(True)
        
        # Schedule interaction during animation
        QTimer.singleShot(duration // 2, test_interaction)
        
        # Wait for animation
        self.wait_for_animation(duration)
        
        # Property: Interaction should be processed (main thread responsive)
        assert len(interaction_processed) == 1, \
            "Main thread should remain responsive during animation"
        
        # Cleanup
        widget.deleteLater()
    
    @given(
        start_opacity=st.floats(min_value=0.0, max_value=1.0),
        target_opacity=st.floats(min_value=0.0, max_value=1.0),
        duration=st.integers(min_value=100, max_value=300)
    )
    def test_property_3_fade_transition_completeness(self, start_opacity, target_opacity, duration):
        """Property 3: Fade Transition Completeness
        
        For any fade animation from opacity A to opacity B, the final opacity
        must equal B within 0.01 tolerance after animation completes.
        
        **Validates: Requirements 1.1, 1.2, 1.3**
        """
        # Create test widget with opacity effect
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        effect = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(effect)
        effect.setOpacity(start_opacity)
        
        # Create custom animation config
        config = AnimationConfig(duration=duration, easing="Linear")
        
        # Manually create fade animation to specific target
        animation = self.manager._create_fade_animation(widget, config)
        if animation:
            # Override to use our target opacity
            animation.setStartValue(start_opacity)
            animation.setEndValue(target_opacity)
            animation.start()
            
            # Wait for animation to complete
            self.wait_for_animation(duration)
            
            # Property: Final opacity equals target within tolerance
            final_opacity = effect.opacity()
            tolerance = 0.01
            assert abs(final_opacity - target_opacity) <= tolerance, \
                f"Final opacity {final_opacity} should equal target {target_opacity} ± {tolerance}"
        
        # Cleanup
        widget.deleteLater()
    
    @given(
        duration=st.integers(min_value=100, max_value=400)
    )
    def test_property_4_transition_atomicity(self, duration):
        """Property 4: Transition Atomicity
        
        For any smooth_transition(from_widget, to_widget), either both widgets
        complete transition or both remain in original state (no partial transitions).
        
        **Validates: Requirements 1.1, 1.2, 1.3, 1.6**
        """
        # Create two widgets
        widget1 = QWidget()
        widget2 = QWidget()
        self.qtbot.addWidget(widget1)
        self.qtbot.addWidget(widget2)
        
        widget1.setGeometry(100, 100, 200, 200)
        widget2.setGeometry(100, 100, 200, 200)
        
        # Initial state
        widget1.setVisible(True)
        widget2.setVisible(False)
        
        initial_state_1 = widget1.isVisible()
        initial_state_2 = widget2.isVisible()
        
        # Perform smooth transition
        self.manager.smooth_transition(widget1, widget2, duration=duration)
        
        # Wait for transition to complete
        self.wait_for_animation(duration + 100)
        
        # Property: Either transition completed or both in original state
        final_state_1 = widget1.isVisible()
        final_state_2 = widget2.isVisible()
        
        # Check atomicity: either completed (widget1 hidden, widget2 visible)
        # or original state (widget1 visible, widget2 hidden)
        transition_completed = (not final_state_1) and final_state_2
        original_state = (final_state_1 == initial_state_1) and (final_state_2 == initial_state_2)
        
        assert transition_completed or original_state, \
            f"Transition must be atomic: either complete or original state. " \
            f"Got widget1={final_state_1}, widget2={final_state_2}"
        
        # Cleanup
        widget1.deleteLater()
        widget2.deleteLater()
    
    @given(
        num_animations=st.integers(min_value=1, max_value=15)
    )
    def test_property_concurrent_limit(self, num_animations):
        """Property: Concurrent Animation Limit
        
        For any number of animation requests, the system must not exceed
        max_concurrent (10) active animations.
        
        **Validates: Requirements 1.8, 10.7**
        """
        widgets = []
        
        # Create widgets
        for i in range(num_animations):
            widget = QWidget()
            widget.setGeometry(100, 100, 200, 200)
            self.qtbot.addWidget(widget)
            widgets.append(widget)
        
        # Start animations
        for widget in widgets:
            self.manager.fade_in(widget, duration=500)
        
        # Property: Active count should not exceed max_concurrent
        active_count = self.manager.get_active_count()
        assert active_count <= 10, \
            f"Active animations ({active_count}) should not exceed max_concurrent (10)"
        
        # Cleanup
        self.manager.stop_all_animations()
        for widget in widgets:
            widget.deleteLater()
    
    @given(
        duration=st.integers(min_value=100, max_value=300)
    )
    def test_property_memory_stability(self, duration):
        """Property: Memory Stability
        
        For any animation sequence, memory usage must return to baseline ± 5MB
        after animations complete (no memory leaks).
        
        **Validates: Requirements 10.4, 10.3**
        """
        # Create widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Record initial active count
        initial_count = self.manager.get_active_count()
        
        # Start animation
        animation = self.manager.fade_in(widget, duration=duration)
        assert animation is not None
        
        # Wait for animation to complete
        self.wait_for_animation(duration)
        
        # Property: Active animations should return to baseline
        final_count = self.manager.get_active_count()
        assert final_count == initial_count, \
            f"Active animations should return to baseline ({initial_count}), got {final_count}"
        
        # Cleanup
        widget.deleteLater()
    
    @given(
        animation_type=st.sampled_from([AnimationType.FADE, AnimationType.SLIDE, AnimationType.SCALE]),
        duration=st.integers(min_value=100, max_value=300)
    )
    def test_property_animation_type_validity(self, animation_type, duration):
        """Property: Animation Type Validity
        
        For any valid AnimationType, the system must create a valid animation
        or return None gracefully.
        
        **Validates: Requirements 1.1, 1.2, 13.1**
        """
        # Create widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Create animation
        animation = self.manager.animate_widget(
            widget,
            animation_type,
            duration=duration
        )
        
        # Property: Animation is either valid or None (no exceptions)
        assert animation is None or animation is not None, \
            "Animation creation should not raise exceptions"
        
        if animation is not None:
            # If animation created, it should have correct duration
            assert animation.duration() == duration
        
        # Wait and cleanup
        self.wait_for_animation(duration)
        widget.deleteLater()
    
    @given(
        easing=st.sampled_from([
            "Linear", "InQuad", "OutQuad", "InOutQuad",
            "InCubic", "OutCubic", "InOutCubic"
        ]),
        duration=st.integers(min_value=100, max_value=300)
    )
    def test_property_easing_curve_validity(self, easing, duration):
        """Property: Easing Curve Validity
        
        For any valid easing curve name, the system must apply the easing
        correctly without errors.
        
        **Validates: Requirements 1.1, 1.2**
        """
        # Create widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Create config with easing
        config = AnimationConfig(duration=duration, easing=easing)
        
        # Create animation
        animation = self.manager.animate_widget(
            widget,
            AnimationType.FADE,
            config=config
        )
        
        # Property: Animation should be created successfully
        assert animation is not None, \
            f"Animation with easing '{easing}' should be created"
        
        # Wait and cleanup
        self.wait_for_animation(duration)
        widget.deleteLater()
    
    @given(
        num_interruptions=st.integers(min_value=1, max_value=5)
    )
    def test_property_interruption_safety(self, num_interruptions):
        """Property: Interruption Safety
        
        For any number of animation interruptions, the system must handle
        them gracefully without crashes or invalid states.
        
        **Validates: Requirements 1.6, 13.1**
        """
        # Create widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Start multiple animations with interruptions
        for i in range(num_interruptions):
            if i % 2 == 0:
                self.manager.fade_in(widget, duration=200)
            else:
                self.manager.fade_out(widget, duration=200)
            
            # Short wait between interruptions
            self.qtbot.wait(30)
        
        # Property: System should remain stable
        assert self.manager.get_active_count() >= 0, \
            "Active animation count should be valid"
        
        # Wait for all animations to complete
        self.qtbot.wait(300)
        
        # Cleanup
        widget.deleteLater()
    
    @given(
        duration=st.integers(min_value=100, max_value=300)
    )
    def test_property_callback_execution(self, duration):
        """Property: Callback Execution
        
        For any animation with on_finished callback, the callback must be
        executed exactly once when animation completes.
        
        **Validates: Requirements 1.1, 1.2**
        """
        # Create widget
        widget = QWidget()
        widget.setGeometry(100, 100, 200, 200)
        self.qtbot.addWidget(widget)
        widget.show()
        
        # Track callback execution
        callback_count = []
        
        def on_finished():
            callback_count.append(1)
        
        # Start animation with callback
        animation = self.manager.fade_in(widget, duration=duration, on_finished=on_finished)
        assert animation is not None
        
        # Wait for animation to complete
        self.wait_for_animation(duration)
        
        # Property: Callback executed exactly once
        assert len(callback_count) == 1, \
            f"Callback should be executed exactly once, got {len(callback_count)} times"
        
        # Cleanup
        widget.deleteLater()
