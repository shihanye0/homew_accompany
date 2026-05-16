"""Animation manager for PyQt6 UI components."""

from typing import Optional, Callable, Dict, List
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QObject, pyqtSignal
from PyQt6.QtWidgets import QWidget, QGraphicsOpacityEffect
from .animation_config import AnimationConfig, AnimationType, DEFAULT_CONFIGS


# Import performance monitor (lazy import to avoid circular dependencies)
def _get_performance_monitor():
    """Lazy import of performance monitor"""
    try:
        from ..utils.performance_monitor import get_performance_monitor
        return get_performance_monitor()
    except ImportError:
        return None


class AnimationManager(QObject):
    """Manages UI animations with pooling and cleanup.
    
    Provides centralized animation management with automatic cleanup,
    animation pooling (max 10 concurrent), and memory leak prevention.
    """
    
    animation_started = pyqtSignal(str)  # Animation ID
    animation_finished = pyqtSignal(str)  # Animation ID
    
    def __init__(self, max_concurrent: int = 10):
        """Initialize animation manager.
        
        Args:
            max_concurrent: Maximum number of concurrent animations (default: 10)
        """
        super().__init__()
        self._active_animations: Dict[str, QPropertyAnimation] = {}
        self._max_concurrent = max_concurrent
        self._animation_counter = 0
    
    def animate_widget(
        self,
        widget: QWidget,
        animation_type: AnimationType,
        duration: Optional[int] = None,
        on_finished: Optional[Callable] = None,
        config: Optional[AnimationConfig] = None
    ) -> Optional[QPropertyAnimation]:
        """Animate a widget with specified animation type.
        
        Args:
            widget: Target widget to animate
            animation_type: Type of animation (FADE_IN, FADE_OUT, etc.)
            duration: Animation duration in ms (overrides config)
            on_finished: Optional callback when animation completes
            config: Optional custom animation configuration
            
        Returns:
            QPropertyAnimation object or None if animation limit reached
        """
        if widget is None:
            return None
        
        # Check concurrent animation limit
        if len(self._active_animations) >= self._max_concurrent:
            # Clean up finished animations
            self._cleanup_finished_animations()
            
            # Still at limit, skip this animation
            if len(self._active_animations) >= self._max_concurrent:
                return None
        
        # Get configuration
        if config is None:
            config = DEFAULT_CONFIGS.get(animation_type, AnimationConfig())
        
        # Override duration if provided
        if duration is not None:
            config.duration = duration
        
        # Create animation based on type
        animation = None
        if animation_type == AnimationType.FADE:
            animation = self._create_fade_animation(widget, config)
        elif animation_type == AnimationType.SLIDE:
            animation = self._create_slide_animation(widget, config)
        elif animation_type == AnimationType.SCALE:
            animation = self._create_scale_animation(widget, config)
        
        if animation is None:
            return None
        
        # Generate unique ID
        animation_id = f"anim_{self._animation_counter}"
        self._animation_counter += 1
        
        # Store animation
        self._active_animations[animation_id] = animation
        
        # Connect signals
        animation.finished.connect(lambda: self._on_animation_finished(animation_id))
        if on_finished:
            animation.finished.connect(on_finished)
        
        # Emit started signal
        self.animation_started.emit(animation_id)
        
        # Record frame for performance monitoring
        perf_monitor = _get_performance_monitor()
        if perf_monitor:
            perf_monitor.record_frame(len(self._active_animations))
        
        # Start animation
        animation.start()
        
        return animation
    
    def fade_in(
        self,
        widget: QWidget,
        duration: int = 300,
        on_finished: Optional[Callable] = None
    ) -> Optional[QPropertyAnimation]:
        """Fade in a widget from opacity 0 to 1.
        
        Args:
            widget: Widget to fade in
            duration: Animation duration in ms
            on_finished: Optional callback when complete
            
        Returns:
            Animation object or None
        """
        if widget is None:
            return None
        
        # Ensure widget has opacity effect
        if widget.graphicsEffect() is None or not isinstance(
            widget.graphicsEffect(), QGraphicsOpacityEffect
        ):
            effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(effect)
        
        effect = widget.graphicsEffect()
        effect.setOpacity(0.0)
        widget.setVisible(True)
        
        config = AnimationConfig(duration=duration, easing="OutCubic")
        return self.animate_widget(widget, AnimationType.FADE, duration, on_finished, config)
    
    def fade_out(
        self,
        widget: QWidget,
        duration: int = 300,
        on_finished: Optional[Callable] = None,
        hide_on_finish: bool = True
    ) -> Optional[QPropertyAnimation]:
        """Fade out a widget from opacity 1 to 0.
        
        Args:
            widget: Widget to fade out
            duration: Animation duration in ms
            on_finished: Optional callback when complete
            hide_on_finish: Whether to hide widget after fade out
            
        Returns:
            Animation object or None
        """
        if widget is None:
            return None
        
        # Ensure widget has opacity effect
        if widget.graphicsEffect() is None or not isinstance(
            widget.graphicsEffect(), QGraphicsOpacityEffect
        ):
            effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(effect)
        
        effect = widget.graphicsEffect()
        effect.setOpacity(1.0)
        
        def on_fade_complete():
            if hide_on_finish:
                widget.setVisible(False)
            if on_finished:
                on_finished()
        
        config = AnimationConfig(duration=duration, easing="OutCubic")
        return self.animate_widget(
            widget, AnimationType.FADE, duration, on_fade_complete, config
        )
    
    def smooth_transition(
        self,
        from_widget: QWidget,
        to_widget: QWidget,
        duration: int = 400
    ) -> None:
        """Perform smooth transition between two widgets.
        
        Fades out from_widget and fades in to_widget with slight overlap.
        
        Args:
            from_widget: Widget to fade out
            to_widget: Widget to fade in
            duration: Transition duration in ms
        """
        if from_widget is None or to_widget is None:
            return
        
        # Fade out from_widget
        self.fade_out(from_widget, duration // 2, hide_on_finish=True)
        
        # Fade in to_widget after short delay
        def start_fade_in():
            self.fade_in(to_widget, duration // 2)
        
        # Use timer for delay
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(duration // 4, start_fade_in)
    
    def _create_fade_animation(
        self,
        widget: QWidget,
        config: AnimationConfig
    ) -> Optional[QPropertyAnimation]:
        """Create fade animation for widget."""
        # Ensure opacity effect exists
        effect = widget.graphicsEffect()
        if effect is None or not isinstance(effect, QGraphicsOpacityEffect):
            effect = QGraphicsOpacityEffect(widget)
            widget.setGraphicsEffect(effect)
        
        animation = QPropertyAnimation(effect, b"opacity")
        animation.setDuration(config.duration)
        animation.setEasingCurve(self._get_easing_curve(config.easing))
        
        # Determine start and end values based on current opacity
        current_opacity = effect.opacity()
        if current_opacity < 0.5:
            # Currently hidden, fade in
            animation.setStartValue(0.0)
            animation.setEndValue(1.0)
        else:
            # Currently visible, fade out
            animation.setStartValue(1.0)
            animation.setEndValue(0.0)
        
        return animation
    
    def _create_slide_animation(
        self,
        widget: QWidget,
        config: AnimationConfig
    ) -> Optional[QPropertyAnimation]:
        """Create slide animation for widget."""
        animation = QPropertyAnimation(widget, b"geometry")
        animation.setDuration(config.duration)
        animation.setEasingCurve(self._get_easing_curve(config.easing))
        
        # Get current geometry
        current_geo = widget.geometry()
        
        # Slide from right (example - can be customized)
        start_geo = current_geo.translated(100, 0)
        animation.setStartValue(start_geo)
        animation.setEndValue(current_geo)
        
        return animation
    
    def _create_scale_animation(
        self,
        widget: QWidget,
        config: AnimationConfig
    ) -> Optional[QPropertyAnimation]:
        """Create scale animation for widget."""
        animation = QPropertyAnimation(widget, b"geometry")
        animation.setDuration(config.duration)
        animation.setEasingCurve(self._get_easing_curve(config.easing))
        
        # Get current geometry
        current_geo = widget.geometry()
        
        # Scale from 0.9 to 1.0
        center = current_geo.center()
        scaled_geo = current_geo.adjusted(
            int(current_geo.width() * 0.05),
            int(current_geo.height() * 0.05),
            -int(current_geo.width() * 0.05),
            -int(current_geo.height() * 0.05)
        )
        
        animation.setStartValue(scaled_geo)
        animation.setEndValue(current_geo)
        
        return animation
    
    def _get_easing_curve(self, easing_name: str) -> QEasingCurve.Type:
        """Convert easing name to Qt easing curve type."""
        easing_map = {
            "Linear": QEasingCurve.Type.Linear,
            "InQuad": QEasingCurve.Type.InQuad,
            "OutQuad": QEasingCurve.Type.OutQuad,
            "InOutQuad": QEasingCurve.Type.InOutQuad,
            "InCubic": QEasingCurve.Type.InCubic,
            "OutCubic": QEasingCurve.Type.OutCubic,
            "InOutCubic": QEasingCurve.Type.InOutCubic,
            "InQuart": QEasingCurve.Type.InQuart,
            "OutQuart": QEasingCurve.Type.OutQuart,
            "InOutQuart": QEasingCurve.Type.InOutQuart,
            "InBack": QEasingCurve.Type.InBack,
            "OutBack": QEasingCurve.Type.OutBack,
            "InOutBack": QEasingCurve.Type.InOutBack,
            "InBounce": QEasingCurve.Type.InBounce,
            "OutBounce": QEasingCurve.Type.OutBounce,
            "InOutBounce": QEasingCurve.Type.InOutBounce,
            "InElastic": QEasingCurve.Type.InElastic,
            "OutElastic": QEasingCurve.Type.OutElastic,
            "InOutElastic": QEasingCurve.Type.InOutElastic,
        }
        return easing_map.get(easing_name, QEasingCurve.Type.OutCubic)
    
    def _on_animation_finished(self, animation_id: str) -> None:
        """Handle animation finished event."""
        if animation_id in self._active_animations:
            animation = self._active_animations[animation_id]
            # Clean up
            animation.deleteLater()
            del self._active_animations[animation_id]
            
            # Emit finished signal
            self.animation_finished.emit(animation_id)
    
    def _cleanup_finished_animations(self) -> None:
        """Remove finished animations from active pool."""
        finished_ids = []
        for anim_id, animation in self._active_animations.items():
            if animation.state() == QPropertyAnimation.State.Stopped:
                finished_ids.append(anim_id)
        
        for anim_id in finished_ids:
            animation = self._active_animations[anim_id]
            animation.deleteLater()
            del self._active_animations[anim_id]
    
    def stop_all_animations(self) -> None:
        """Stop and clean up all active animations."""
        for animation in self._active_animations.values():
            animation.stop()
            animation.deleteLater()
        self._active_animations.clear()
    
    def get_active_count(self) -> int:
        """Get number of currently active animations."""
        return len(self._active_animations)
