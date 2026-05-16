"""
Accessibility utilities for PyQt6 desktop client.

This module provides accessibility features including keyboard navigation,
focus indicators, and reduced motion support.
"""

from typing import Optional
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtGui import QPalette, QColor


class AccessibilityManager:
    """
    Manages accessibility features for the application
    
    Features:
    - Keyboard navigation support
    - Visible focus indicators (3:1 contrast)
    - Reduced motion detection
    - WCAG AA compliance helpers
    """
    
    # Focus indicator colors (3:1 contrast minimum)
    FOCUS_COLOR_LIGHT = "#0066CC"  # Blue for light theme
    FOCUS_COLOR_DARK = "#66B3FF"   # Light blue for dark theme
    FOCUS_WIDTH = 2  # pixels
    
    def __init__(self):
        self.settings = QSettings("HomeworkAccompany", "Accessibility")
        self._reduced_motion = self._load_reduced_motion_preference()
    
    def _load_reduced_motion_preference(self) -> bool:
        """Load reduced motion preference from settings"""
        return self.settings.value("reduced_motion", False, type=bool)
    
    def save_reduced_motion_preference(self, enabled: bool):
        """Save reduced motion preference"""
        self._reduced_motion = enabled
        self.settings.setValue("reduced_motion", enabled)
    
    def is_reduced_motion_enabled(self) -> bool:
        """Check if reduced motion is enabled"""
        return self._reduced_motion
    
    def enable_keyboard_navigation(self, widget: QWidget):
        """
        Enable keyboard navigation for a widget and its children
        
        Args:
            widget: Widget to enable keyboard navigation for
        """
        # Enable tab focus for the widget
        widget.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        
        # Enable tab focus for all child widgets
        for child in widget.findChildren(QWidget):
            if child.isEnabled() and child.isVisible():
                # Set appropriate focus policy based on widget type
                if hasattr(child, 'clicked'):  # Buttons
                    child.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
                elif hasattr(child, 'textChanged'):  # Text inputs
                    child.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
                elif hasattr(child, 'currentIndexChanged'):  # Combo boxes
                    child.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    
    def apply_focus_indicator(self, widget: QWidget, is_dark_theme: bool = False):
        """
        Apply visible focus indicator to a widget
        
        Args:
            widget: Widget to apply focus indicator to
            is_dark_theme: Whether dark theme is active
        """
        focus_color = self.FOCUS_COLOR_DARK if is_dark_theme else self.FOCUS_COLOR_LIGHT
        
        # Apply focus indicator stylesheet
        current_style = widget.styleSheet()
        focus_style = f"""
            QWidget:focus {{
                border: {self.FOCUS_WIDTH}px solid {focus_color};
                outline: none;
            }}
        """
        
        # Merge with existing stylesheet
        if current_style:
            widget.setStyleSheet(current_style + "\n" + focus_style)
        else:
            widget.setStyleSheet(focus_style)
    
    def apply_focus_indicators_recursive(self, widget: QWidget, is_dark_theme: bool = False):
        """
        Apply focus indicators to a widget and all its children
        
        Args:
            widget: Root widget
            is_dark_theme: Whether dark theme is active
        """
        self.apply_focus_indicator(widget, is_dark_theme)
        
        for child in widget.findChildren(QWidget):
            if child.focusPolicy() != Qt.FocusPolicy.NoFocus:
                self.apply_focus_indicator(child, is_dark_theme)
    
    @staticmethod
    def calculate_contrast_ratio(color1: QColor, color2: QColor) -> float:
        """
        Calculate contrast ratio between two colors (WCAG formula)
        
        Args:
            color1: First color
            color2: Second color
            
        Returns:
            Contrast ratio (1.0 to 21.0)
        """
        def relative_luminance(color: QColor) -> float:
            """Calculate relative luminance of a color"""
            r = color.redF()
            g = color.greenF()
            b = color.blueF()
            
            # Apply gamma correction
            def adjust(c):
                return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
            
            r = adjust(r)
            g = adjust(g)
            b = adjust(b)
            
            return 0.2126 * r + 0.7152 * g + 0.0722 * b
        
        l1 = relative_luminance(color1)
        l2 = relative_luminance(color2)
        
        # Ensure l1 is the lighter color
        if l1 < l2:
            l1, l2 = l2, l1
        
        return (l1 + 0.05) / (l2 + 0.05)
    
    @staticmethod
    def meets_wcag_aa(foreground: QColor, background: QColor, large_text: bool = False) -> bool:
        """
        Check if color combination meets WCAG AA standards
        
        Args:
            foreground: Foreground color (text)
            background: Background color
            large_text: Whether text is large (18pt+ or 14pt+ bold)
            
        Returns:
            True if meets WCAG AA standards
        """
        ratio = AccessibilityManager.calculate_contrast_ratio(foreground, background)
        
        # WCAG AA requirements:
        # - Normal text: 4.5:1
        # - Large text: 3:1
        required_ratio = 3.0 if large_text else 4.5
        
        return ratio >= required_ratio
    
    @staticmethod
    def meets_wcag_aaa(foreground: QColor, background: QColor, large_text: bool = False) -> bool:
        """
        Check if color combination meets WCAG AAA standards
        
        Args:
            foreground: Foreground color (text)
            background: Background color
            large_text: Whether text is large (18pt+ or 14pt+ bold)
            
        Returns:
            True if meets WCAG AAA standards
        """
        ratio = AccessibilityManager.calculate_contrast_ratio(foreground, background)
        
        # WCAG AAA requirements:
        # - Normal text: 7:1
        # - Large text: 4.5:1
        required_ratio = 4.5 if large_text else 7.0
        
        return ratio >= required_ratio
    
    def setup_keyboard_shortcuts(self, widget: QWidget, shortcuts: dict):
        """
        Setup keyboard shortcuts with accessibility in mind
        
        Args:
            widget: Widget to add shortcuts to
            shortcuts: Dictionary of {key_sequence: callback}
        """
        from PyQt6.QtGui import QShortcut, QKeySequence
        
        for key_sequence, callback in shortcuts.items():
            shortcut = QShortcut(QKeySequence(key_sequence), widget)
            shortcut.activated.connect(callback)
            
            # Set accessible description
            if hasattr(widget, 'setAccessibleDescription'):
                desc = f"Keyboard shortcut: {key_sequence}"
                widget.setAccessibleDescription(desc)


# Global accessibility manager instance
_accessibility_manager: Optional[AccessibilityManager] = None


def get_accessibility_manager() -> AccessibilityManager:
    """Get global accessibility manager instance"""
    global _accessibility_manager
    if _accessibility_manager is None:
        _accessibility_manager = AccessibilityManager()
    return _accessibility_manager
