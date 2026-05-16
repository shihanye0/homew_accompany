"""
Responsive Layout Manager for PyQt6 Desktop Client

This module provides responsive layout management with breakpoint-based adaptation.
Supports smooth transitions between different layout configurations based on window size.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any, Callable
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from PyQt6.QtWidgets import QWidget


@dataclass
class ResponsiveBreakpoint:
    """
    Responsive design breakpoint configuration
    
    Attributes:
        name: Breakpoint identifier (e.g., "mobile", "tablet", "desktop", "wide")
        min_width: Minimum width in pixels for this breakpoint
        max_width: Maximum width in pixels (None for unbounded)
        layout_config: Dictionary containing layout configuration for this breakpoint
    """
    name: str
    min_width: int
    max_width: Optional[int]
    layout_config: Dict[str, Any]
    
    def matches(self, width: int) -> bool:
        """
        Check if a given width matches this breakpoint
        
        Args:
            width: Window width in pixels
            
        Returns:
            True if width falls within this breakpoint's range
        """
        if self.max_width is None:
            return width >= self.min_width
        return self.min_width <= width <= self.max_width


class ResponsiveLayoutManager(QObject):
    """
    Manages responsive layouts with breakpoint-based adaptation
    
    Features:
    - Multiple breakpoint support
    - Smooth animated transitions between layouts
    - Debounced resize handling
    - Responsive value scaling
    
    Signals:
        breakpoint_changed: Emitted when breakpoint changes (old_name, new_name)
        layout_applied: Emitted when layout is applied (breakpoint_name)
    """
    
    breakpoint_changed = pyqtSignal(str, str)  # old_breakpoint, new_breakpoint
    layout_applied = pyqtSignal(str)  # breakpoint_name
    
    def __init__(self):
        super().__init__()
        self.breakpoints: list[ResponsiveBreakpoint] = []
        self.current_breakpoint: Optional[ResponsiveBreakpoint] = None
        
        # Debounce timer for resize events (100ms)
        self._resize_timer = QTimer()
        self._resize_timer.setSingleShot(True)
        self._resize_timer.setInterval(100)
        self._pending_width: Optional[int] = None
        self._pending_widget: Optional[QWidget] = None
        
        # Initialize default breakpoints
        self._init_default_breakpoints()
    
    def _init_default_breakpoints(self):
        """Initialize default responsive breakpoints"""
        # Mobile: < 1024px
        self.add_breakpoint(ResponsiveBreakpoint(
            name="mobile",
            min_width=0,
            max_width=1023,
            layout_config={
                "columns": 1,
                "spacing": 10,
                "font_scale": 0.9,
                "compact": True
            }
        ))
        
        # Tablet: 1024-1439px
        self.add_breakpoint(ResponsiveBreakpoint(
            name="tablet",
            min_width=1024,
            max_width=1439,
            layout_config={
                "columns": 2,
                "spacing": 15,
                "font_scale": 0.95,
                "compact": False
            }
        ))
        
        # Desktop: 1440-1919px
        self.add_breakpoint(ResponsiveBreakpoint(
            name="desktop",
            min_width=1440,
            max_width=1919,
            layout_config={
                "columns": 3,
                "spacing": 20,
                "font_scale": 1.0,
                "compact": False
            }
        ))
        
        # Wide: >= 1920px
        self.add_breakpoint(ResponsiveBreakpoint(
            name="wide",
            min_width=1920,
            max_width=None,
            layout_config={
                "columns": 4,
                "spacing": 25,
                "font_scale": 1.1,
                "compact": False
            }
        ))
    
    def add_breakpoint(self, breakpoint: ResponsiveBreakpoint) -> None:
        """
        Add a responsive breakpoint
        
        Args:
            breakpoint: ResponsiveBreakpoint configuration
        """
        self.breakpoints.append(breakpoint)
        # Sort breakpoints by min_width for efficient lookup
        self.breakpoints.sort(key=lambda bp: bp.min_width)
    
    def get_current_breakpoint(self, width: int) -> Optional[ResponsiveBreakpoint]:
        """
        Get current breakpoint based on width
        
        Args:
            width: Window width in pixels
            
        Returns:
            ResponsiveBreakpoint that matches the width, or None if no match
        """
        for breakpoint in self.breakpoints:
            if breakpoint.matches(width):
                return breakpoint
        return None
    
    def apply_layout(
        self,
        widget: QWidget,
        width: int,
        animated: bool = True,
        on_complete: Optional[Callable] = None
    ) -> None:
        """
        Apply responsive layout to widget based on width
        
        Args:
            widget: Target widget to apply layout to
            width: Current window width in pixels
            animated: Whether to use animated transition (default: True)
            on_complete: Optional callback when layout application completes
        """
        if widget is None or width <= 0:
            return
        
        # Get breakpoint for current width
        new_breakpoint = self.get_current_breakpoint(width)
        if new_breakpoint is None:
            return
        
        # Check if breakpoint changed
        old_breakpoint = self.current_breakpoint
        breakpoint_changed = (
            old_breakpoint is None or 
            old_breakpoint.name != new_breakpoint.name
        )
        
        if breakpoint_changed:
            # Emit breakpoint changed signal
            old_name = old_breakpoint.name if old_breakpoint else "none"
            self.breakpoint_changed.emit(old_name, new_breakpoint.name)
            
            # Update current breakpoint
            self.current_breakpoint = new_breakpoint
        
        # Apply layout configuration
        self._apply_layout_config(widget, new_breakpoint.layout_config)
        
        # Emit layout applied signal
        self.layout_applied.emit(new_breakpoint.name)
        
        # Call completion callback if provided
        if on_complete:
            on_complete()
    
    def apply_layout_debounced(
        self,
        widget: QWidget,
        width: int,
        on_complete: Optional[Callable] = None
    ) -> None:
        """
        Apply responsive layout with debouncing for resize events
        
        This method debounces rapid resize events to avoid excessive layout calculations.
        Layout will be applied 100ms after the last resize event.
        
        Args:
            widget: Target widget to apply layout to
            width: Current window width in pixels
            on_complete: Optional callback when layout application completes
        """
        # Store pending values
        self._pending_widget = widget
        self._pending_width = width
        
        # Disconnect previous connection if exists
        try:
            self._resize_timer.timeout.disconnect()
        except TypeError:
            pass
        
        # Connect new callback
        def apply_pending():
            if self._pending_widget and self._pending_width:
                self.apply_layout(
                    self._pending_widget,
                    self._pending_width,
                    animated=True,
                    on_complete=on_complete
                )
        
        self._resize_timer.timeout.connect(apply_pending)
        
        # Restart timer
        self._resize_timer.start()
    
    def calculate_responsive_value(
        self,
        base_value: float,
        breakpoint_name: Optional[str] = None
    ) -> float:
        """
        Calculate responsive value based on current or specified breakpoint
        
        Args:
            base_value: Base value to scale
            breakpoint_name: Optional breakpoint name (uses current if None)
            
        Returns:
            Scaled value based on breakpoint's font_scale factor
        """
        if breakpoint_name:
            # Find specified breakpoint
            breakpoint = next(
                (bp for bp in self.breakpoints if bp.name == breakpoint_name),
                None
            )
        else:
            # Use current breakpoint
            breakpoint = self.current_breakpoint
        
        if breakpoint is None:
            return base_value
        
        # Get scale factor from layout config
        scale_factor = breakpoint.layout_config.get("font_scale", 1.0)
        return base_value * scale_factor
    
    def _apply_layout_config(
        self,
        widget: QWidget,
        config: Dict[str, Any]
    ) -> None:
        """
        Apply layout configuration to widget
        
        This is a helper method that applies the layout configuration.
        Subclasses or users can override this to customize layout application.
        
        Args:
            widget: Target widget
            config: Layout configuration dictionary
        """
        # Store config as widget property for access by other components
        widget.setProperty("responsive_config", config)
        
        # Trigger widget update
        widget.update()
    
    def get_breakpoint_config(
        self,
        breakpoint_name: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get layout configuration for a specific breakpoint
        
        Args:
            breakpoint_name: Name of the breakpoint
            
        Returns:
            Layout configuration dictionary, or None if breakpoint not found
        """
        breakpoint = next(
            (bp for bp in self.breakpoints if bp.name == breakpoint_name),
            None
        )
        return breakpoint.layout_config if breakpoint else None
    
    def is_mobile(self) -> bool:
        """Check if current breakpoint is mobile"""
        return self.current_breakpoint and self.current_breakpoint.name == "mobile"
    
    def is_tablet(self) -> bool:
        """Check if current breakpoint is tablet"""
        return self.current_breakpoint and self.current_breakpoint.name == "tablet"
    
    def is_desktop(self) -> bool:
        """Check if current breakpoint is desktop"""
        return self.current_breakpoint and self.current_breakpoint.name == "desktop"
    
    def is_wide(self) -> bool:
        """Check if current breakpoint is wide"""
        return self.current_breakpoint and self.current_breakpoint.name == "wide"
