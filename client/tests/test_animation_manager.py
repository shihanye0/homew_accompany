"""Unit tests for animation manager."""

import sys
from pathlib import Path

# Add client/src to path
client_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(client_src))

import pytest
from PyQt6.QtWidgets import QWidget, QGraphicsOpacityEffect
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtTest import QTest

from ui.animations import AnimationManager, AnimationType, AnimationConfig


@pytest.fixture
def animation_manager(qtbot):
    """Create animation manager instance."""
    manager = AnimationManager(max_concurrent=10)
    yield manager
    # Cleanup
    manager.stop_all_animations()


@pytest.fixture
def test_widget(qtbot):
    """Create test widget."""
    widget = QWidget()
    widget.setGeometry(100, 100, 200, 200)
    qtbot.addWidget(widget)
    widget.show()
    return widget


class TestAnimationManager:
    """Test suite for AnimationManager class."""
    
    def test_initialization(self, animation_manager):
        """Test animation manager initializes correctly."""
        assert animation_manager is not None
        assert animation_manager.get_active_count() == 0
        assert animation_manager._max_concurrent == 10
    
    def test_fade_in_animation(self, qtbot, animation_manager, test_widget):
        """Test fade in animation completes correctly."""
        # Set initial opacity to 0
        effect = QGraphicsOpacityEffect(test_widget)
        test_widget.setGraphicsEffect(effect)
        effect.setOpacity(0.0)
        
        # Start fade in animation
        animation = animation_manager.fade_in(test_widget, duration=100)
        
        assert animation is not None
        assert animation_manager.get_active_count() == 1
        
        # Wait for animation to complete
        qtbot.wait(150)
        
        # Check final opacity
        final_opacity = effect.opacity()
        assert abs(final_opacity - 1.0) < 0.01, f"Expected opacity 1.0, got {final_opacity}"
    
    def test_fade_out_animation(self, qtbot, animation_manager, test_widget):
        """Test fade out animation completes correctly."""
        # Set initial opacity to 1
        effect = QGraphicsOpacityEffect(test_widget)
        test_widget.setGraphicsEffect(effect)
        effect.setOpacity(1.0)
        
        # Start fade out animation
        animation = animation_manager.fade_out(test_widget, duration=100, hide_on_finish=False)
        
        assert animation is not None
        assert animation_manager.get_active_count() == 1
        
        # Wait for animation to complete
        qtbot.wait(150)
        
        # Check final opacity
        final_opacity = effect.opacity()
        assert abs(final_opacity - 0.0) < 0.01, f"Expected opacity 0.0, got {final_opacity}"
    
    def test_fade_out_hides_widget(self, qtbot, animation_manager, test_widget):
        """Test fade out hides widget when hide_on_finish=True."""
        test_widget.setVisible(True)
        
        # Start fade out with hide
        animation = animation_manager.fade_out(test_widget, duration=100, hide_on_finish=True)
        
        assert animation is not None
        
        # Wait for animation to complete
        qtbot.wait(150)
        
        # Check widget is hidden
        assert not test_widget.isVisible()
    
    def test_smooth_transition(self, qtbot, animation_manager):
        """Test smooth transition between two widgets."""
        # Create two widgets
        widget1 = QWidget()
        widget2 = QWidget()
        qtbot.addWidget(widget1)
        qtbot.addWidget(widget2)
        
        widget1.setGeometry(100, 100, 200, 200)
        widget2.setGeometry(100, 100, 200, 200)
        
        widget1.setVisible(True)
        widget2.setVisible(False)
        
        # Perform smooth transition
        animation_manager.smooth_transition(widget1, widget2, duration=200)
        
        # Wait for transition to complete
        qtbot.wait(300)
        
        # Check widget1 is hidden and widget2 is visible
        assert not widget1.isVisible()
        assert widget2.isVisible()
    
    def test_animation_interruption(self, qtbot, animation_manager, test_widget):
        """Test animation interruption handling."""
        # Start first animation
        animation1 = animation_manager.fade_in(test_widget, duration=200)
        assert animation1 is not None
        
        # Wait a bit
        qtbot.wait(50)
        
        # Start second animation (interrupts first)
        animation2 = animation_manager.fade_out(test_widget, duration=200)
        assert animation2 is not None
        
        # Both animations should be active
        assert animation_manager.get_active_count() >= 1
        
        # Wait for animations to complete
        qtbot.wait(250)
        
        # Should complete without errors
        assert animation_manager.get_active_count() <= 1
    
    def test_invalid_widget_handling(self, animation_manager):
        """Test invalid widget error handling."""
        # Test with None widget
        animation = animation_manager.fade_in(None, duration=100)
        assert animation is None
        
        animation = animation_manager.fade_out(None, duration=100)
        assert animation is None
        
        animation = animation_manager.smooth_transition(None, None, duration=100)
        assert animation is None
    
    def test_max_concurrent_animations(self, qtbot, animation_manager):
        """Test maximum concurrent animation limit."""
        widgets = []
        
        # Create widgets up to max limit
        for i in range(12):  # More than max_concurrent (10)
            widget = QWidget()
            widget.setGeometry(100, 100, 200, 200)
            qtbot.addWidget(widget)
            widgets.append(widget)
        
        # Start animations
        animations = []
        for widget in widgets:
            anim = animation_manager.fade_in(widget, duration=500)
            if anim:
                animations.append(anim)
        
        # Should not exceed max concurrent
        assert animation_manager.get_active_count() <= 10
        
        # Wait for animations to complete
        qtbot.wait(600)
    
    def test_animation_cleanup(self, qtbot, animation_manager, test_widget):
        """Test animation cleanup after completion."""
        # Start animation
        animation = animation_manager.fade_in(test_widget, duration=100)
        assert animation is not None
        
        initial_count = animation_manager.get_active_count()
        assert initial_count == 1
        
        # Wait for animation to complete
        qtbot.wait(150)
        
        # Animation should be cleaned up
        assert animation_manager.get_active_count() == 0
    
    def test_on_finished_callback(self, qtbot, animation_manager, test_widget):
        """Test on_finished callback is called."""
        callback_called = []
        
        def on_finished():
            callback_called.append(True)
        
        # Start animation with callback
        animation = animation_manager.fade_in(test_widget, duration=100, on_finished=on_finished)
        assert animation is not None
        
        # Wait for animation to complete
        qtbot.wait(150)
        
        # Callback should have been called
        assert len(callback_called) == 1
    
    def test_animation_signals(self, qtbot, animation_manager, test_widget):
        """Test animation started and finished signals."""
        started_signals = []
        finished_signals = []
        
        animation_manager.animation_started.connect(lambda anim_id: started_signals.append(anim_id))
        animation_manager.animation_finished.connect(lambda anim_id: finished_signals.append(anim_id))
        
        # Start animation
        animation = animation_manager.fade_in(test_widget, duration=100)
        assert animation is not None
        
        # Started signal should be emitted
        assert len(started_signals) == 1
        
        # Wait for animation to complete
        qtbot.wait(150)
        
        # Finished signal should be emitted
        assert len(finished_signals) == 1
        assert started_signals[0] == finished_signals[0]
    
    def test_stop_all_animations(self, qtbot, animation_manager):
        """Test stopping all animations."""
        widgets = []
        
        # Create multiple widgets
        for i in range(5):
            widget = QWidget()
            widget.setGeometry(100, 100, 200, 200)
            qtbot.addWidget(widget)
            widgets.append(widget)
        
        # Start animations
        for widget in widgets:
            animation_manager.fade_in(widget, duration=500)
        
        assert animation_manager.get_active_count() == 5
        
        # Stop all animations
        animation_manager.stop_all_animations()
        
        # All animations should be stopped
        assert animation_manager.get_active_count() == 0
    
    def test_custom_animation_config(self, qtbot, animation_manager, test_widget):
        """Test animation with custom configuration."""
        config = AnimationConfig(
            duration=150,
            easing="InOutQuad"
        )
        
        animation = animation_manager.animate_widget(
            test_widget,
            AnimationType.FADE,
            config=config
        )
        
        assert animation is not None
        assert animation.duration() == 150
        
        # Wait for animation to complete
        qtbot.wait(200)
    
    def test_animation_duration_override(self, qtbot, animation_manager, test_widget):
        """Test duration parameter overrides config."""
        config = AnimationConfig(duration=300)
        
        animation = animation_manager.animate_widget(
            test_widget,
            AnimationType.FADE,
            duration=100,  # Override
            config=config
        )
        
        assert animation is not None
        assert animation.duration() == 100  # Should use override
        
        # Wait for animation to complete
        qtbot.wait(150)
    
    def test_slide_animation(self, qtbot, animation_manager, test_widget):
        """Test slide animation creates valid animation."""
        animation = animation_manager.animate_widget(
            test_widget,
            AnimationType.SLIDE,
            duration=200
        )
        
        assert animation is not None
        assert animation_manager.get_active_count() == 1
        
        # Wait for animation to complete
        qtbot.wait(250)
    
    def test_scale_animation(self, qtbot, animation_manager, test_widget):
        """Test scale animation creates valid animation."""
        animation = animation_manager.animate_widget(
            test_widget,
            AnimationType.SCALE,
            duration=200
        )
        
        assert animation is not None
        assert animation_manager.get_active_count() == 1
        
        # Wait for animation to complete
        qtbot.wait(250)
    
    def test_opacity_effect_creation(self, qtbot, animation_manager, test_widget):
        """Test opacity effect is created if not present."""
        # Ensure no effect initially
        test_widget.setGraphicsEffect(None)
        assert test_widget.graphicsEffect() is None
        
        # Start fade animation
        animation = animation_manager.fade_in(test_widget, duration=100)
        
        # Effect should be created
        assert test_widget.graphicsEffect() is not None
        assert isinstance(test_widget.graphicsEffect(), QGraphicsOpacityEffect)
        
        # Wait for animation to complete
        qtbot.wait(150)
    
    def test_multiple_transitions(self, qtbot, animation_manager):
        """Test multiple smooth transitions in sequence."""
        widgets = [QWidget() for _ in range(3)]
        for widget in widgets:
            widget.setGeometry(100, 100, 200, 200)
            qtbot.addWidget(widget)
        
        widgets[0].setVisible(True)
        widgets[1].setVisible(False)
        widgets[2].setVisible(False)
        
        # First transition
        animation_manager.smooth_transition(widgets[0], widgets[1], duration=100)
        qtbot.wait(150)
        
        # Second transition
        animation_manager.smooth_transition(widgets[1], widgets[2], duration=100)
        qtbot.wait(150)
        
        # Check final state
        assert not widgets[0].isVisible()
        assert not widgets[1].isVisible()
        assert widgets[2].isVisible()
