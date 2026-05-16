"""
Theme Manager for PyQt6 Desktop Client

This module provides theme management with light/dark mode support,
animated color transitions, and persistent theme preferences.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, Callable
from PyQt6.QtCore import QObject, pyqtSignal, QSettings, QPropertyAnimation, QEasingCurve
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtGui import QPalette, QColor


@dataclass
class ThemeConfig:
    """
    Theme configuration with colors, fonts, and spacing
    
    Attributes:
        name: Theme identifier (e.g., "light", "dark")
        colors: Dictionary of color definitions (hex strings)
        fonts: Dictionary of font configurations
        spacing: Dictionary of spacing values in pixels
    """
    name: str
    colors: Dict[str, str] = field(default_factory=dict)
    fonts: Dict[str, str] = field(default_factory=dict)
    spacing: Dict[str, int] = field(default_factory=dict)
    
    def to_stylesheet(self) -> str:
        """
        Convert theme configuration to Qt stylesheet
        
        Returns:
            Qt stylesheet string
        """
        # Base stylesheet with theme colors
        stylesheet = f"""
        QWidget {{
            background-color: {self.colors.get('background', '#ffffff')};
            color: {self.colors.get('text', '#000000')};
        }}
        
        QPushButton {{
            background-color: {self.colors.get('primary', '#1890ff')};
            color: {self.colors.get('button_text', '#ffffff')};
            border: none;
            border-radius: 4px;
            padding: 8px 16px;
            font-size: 14px;
        }}
        
        QPushButton:hover {{
            background-color: {self.colors.get('primary_hover', '#40a9ff')};
        }}
        
        QPushButton:pressed {{
            background-color: {self.colors.get('primary_active', '#096dd9')};
        }}
        
        QPushButton:disabled {{
            background-color: {self.colors.get('disabled', '#d9d9d9')};
            color: {self.colors.get('text_disabled', '#00000040')};
        }}
        
        QLabel {{
            color: {self.colors.get('text', '#000000')};
            background-color: transparent;
        }}
        
        QLineEdit {{
            background-color: {self.colors.get('input_bg', '#ffffff')};
            color: {self.colors.get('text', '#000000')};
            border: 1px solid {self.colors.get('border', '#d9d9d9')};
            border-radius: 4px;
            padding: 6px 12px;
        }}
        
        QLineEdit:focus {{
            border-color: {self.colors.get('primary', '#1890ff')};
        }}
        
        QTextEdit {{
            background-color: {self.colors.get('input_bg', '#ffffff')};
            color: {self.colors.get('text', '#000000')};
            border: 1px solid {self.colors.get('border', '#d9d9d9')};
            border-radius: 4px;
            padding: 6px 12px;
        }}
        
        QComboBox {{
            background-color: {self.colors.get('input_bg', '#ffffff')};
            color: {self.colors.get('text', '#000000')};
            border: 1px solid {self.colors.get('border', '#d9d9d9')};
            border-radius: 4px;
            padding: 6px 12px;
        }}
        
        QGroupBox {{
            border: 1px solid {self.colors.get('border', '#d9d9d9')};
            border-radius: 4px;
            margin-top: 10px;
            padding-top: 10px;
            color: {self.colors.get('text', '#000000')};
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
            color: {self.colors.get('text_secondary', '#00000073')};
        }}
        
        QMenuBar {{
            background-color: {self.colors.get('surface', '#fafafa')};
            color: {self.colors.get('text', '#000000')};
        }}
        
        QMenuBar::item:selected {{
            background-color: {self.colors.get('primary', '#1890ff')};
            color: {self.colors.get('button_text', '#ffffff')};
        }}
        
        QMenu {{
            background-color: {self.colors.get('surface', '#ffffff')};
            color: {self.colors.get('text', '#000000')};
            border: 1px solid {self.colors.get('border', '#d9d9d9')};
        }}
        
        QMenu::item:selected {{
            background-color: {self.colors.get('primary', '#1890ff')};
            color: {self.colors.get('button_text', '#ffffff')};
        }}
        
        QScrollBar:vertical {{
            background-color: {self.colors.get('surface', '#fafafa')};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background-color: {self.colors.get('scrollbar', '#bfbfbf')};
            border-radius: 6px;
            min-height: 20px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background-color: {self.colors.get('scrollbar_hover', '#8c8c8c')};
        }}
        
        QScrollBar:horizontal {{
            background-color: {self.colors.get('surface', '#fafafa')};
            height: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:horizontal {{
            background-color: {self.colors.get('scrollbar', '#bfbfbf')};
            border-radius: 6px;
            min-width: 20px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background-color: {self.colors.get('scrollbar_hover', '#8c8c8c')};
        }}
        
        QTabWidget::pane {{
            border: 1px solid {self.colors.get('border', '#d9d9d9')};
            border-radius: 4px;
        }}
        
        QTabBar::tab {{
            background-color: {self.colors.get('surface', '#fafafa')};
            color: {self.colors.get('text_secondary', '#00000073')};
            padding: 8px 16px;
            border: 1px solid {self.colors.get('border', '#d9d9d9')};
            border-bottom: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }}
        
        QTabBar::tab:selected {{
            background-color: {self.colors.get('background', '#ffffff')};
            color: {self.colors.get('primary', '#1890ff')};
            border-bottom: 2px solid {self.colors.get('primary', '#1890ff')};
        }}
        
        QDialog {{
            background-color: {self.colors.get('background', '#ffffff')};
        }}
        """
        
        return stylesheet
    
    def get_color(self, key: str, default: str = "#000000") -> str:
        """
        Get color value by key
        
        Args:
            key: Color key
            default: Default color if key not found
            
        Returns:
            Color hex string
        """
        return self.colors.get(key, default)


class ThemeManager(QObject):
    """
    Manages application themes with animated transitions
    
    Features:
    - Light and dark theme support
    - Animated color transitions
    - Theme persistence using QSettings
    - System-wide theme application
    
    Signals:
        theme_changed: Emitted when theme changes (old_theme, new_theme)
        theme_applied: Emitted when theme is fully applied (theme_name)
    """
    
    theme_changed = pyqtSignal(str, str)  # old_theme, new_theme
    theme_applied = pyqtSignal(str)  # theme_name
    
    def __init__(self):
        super().__init__()
        self.themes: Dict[str, ThemeConfig] = {}
        self.current_theme: str = "light"
        self.settings = QSettings("HomeworkAccompany", "ThemePreferences")
        
        # Initialize default themes
        self._init_default_themes()
        
        # Load saved theme preference
        self._load_theme_preference()
    
    def _init_default_themes(self):
        """Initialize default light and dark themes"""
        # Light theme
        light_theme = ThemeConfig(
            name="light",
            colors={
                "primary": "#1890ff",
                "primary_hover": "#40a9ff",
                "primary_active": "#096dd9",
                "background": "#ffffff",
                "surface": "#fafafa",
                "text": "#000000",
                "text_secondary": "#00000073",
                "text_disabled": "#00000040",
                "button_text": "#ffffff",
                "border": "#d9d9d9",
                "input_bg": "#ffffff",
                "disabled": "#d9d9d9",
                "scrollbar": "#bfbfbf",
                "scrollbar_hover": "#8c8c8c",
                "error": "#ff4d4f",
                "warning": "#faad14",
                "success": "#52c41a",
                "info": "#1890ff"
            },
            fonts={
                "default": "Microsoft YaHei, Arial, sans-serif",
                "monospace": "Consolas, Monaco, monospace"
            },
            spacing={
                "xs": 4,
                "sm": 8,
                "md": 16,
                "lg": 24,
                "xl": 32
            }
        )
        self.register_theme("light", light_theme)
        
        # Dark theme
        dark_theme = ThemeConfig(
            name="dark",
            colors={
                "primary": "#177ddc",
                "primary_hover": "#3c9ae8",
                "primary_active": "#0c5aa6",
                "background": "#1f1f1f",
                "surface": "#2a2a2a",
                "text": "#ffffff",
                "text_secondary": "#ffffffa6",
                "text_disabled": "#ffffff40",
                "button_text": "#ffffff",
                "border": "#434343",
                "input_bg": "#2a2a2a",
                "disabled": "#434343",
                "scrollbar": "#595959",
                "scrollbar_hover": "#8c8c8c",
                "error": "#ff7875",
                "warning": "#ffc53d",
                "success": "#73d13d",
                "info": "#40a9ff"
            },
            fonts={
                "default": "Microsoft YaHei, Arial, sans-serif",
                "monospace": "Consolas, Monaco, monospace"
            },
            spacing={
                "xs": 4,
                "sm": 8,
                "md": 16,
                "lg": 24,
                "xl": 32
            }
        )
        self.register_theme("dark", dark_theme)
    
    def register_theme(self, name: str, config: ThemeConfig) -> None:
        """
        Register a theme configuration
        
        Args:
            name: Theme identifier
            config: ThemeConfig object
        """
        self.themes[name] = config
    
    def apply_theme(
        self,
        name: str,
        animated: bool = True,
        on_complete: Optional[Callable] = None
    ) -> None:
        """
        Apply a theme to the application
        
        Args:
            name: Theme name to apply
            animated: Whether to use animated transition (default: True)
            on_complete: Optional callback when theme application completes
        """
        if name not in self.themes:
            print(f"Warning: Theme '{name}' not found")
            return
        
        old_theme = self.current_theme
        if old_theme == name:
            return  # Already using this theme
        
        # Get theme configuration
        theme_config = self.themes[name]
        
        # Emit theme changed signal
        self.theme_changed.emit(old_theme, name)
        
        # Apply theme stylesheet
        app = QApplication.instance()
        if app:
            stylesheet = theme_config.to_stylesheet()
            app.setStyleSheet(stylesheet)
        
        # Update current theme
        self.current_theme = name
        
        # Save theme preference
        self._save_theme_preference(name)
        
        # Emit theme applied signal
        self.theme_applied.emit(name)
        
        # Call completion callback if provided
        if on_complete:
            on_complete()
    
    def toggle_dark_mode(self) -> None:
        """
        Toggle between light and dark themes
        """
        if self.current_theme == "light":
            self.apply_theme("dark", animated=True)
        else:
            self.apply_theme("light", animated=True)
    
    def get_current_theme(self) -> Optional[ThemeConfig]:
        """
        Get current theme configuration
        
        Returns:
            Current ThemeConfig or None if not set
        """
        return self.themes.get(self.current_theme)
    
    def get_theme(self, name: str) -> Optional[ThemeConfig]:
        """
        Get theme configuration by name
        
        Args:
            name: Theme name
            
        Returns:
            ThemeConfig or None if not found
        """
        return self.themes.get(name)
    
    def is_dark_mode(self) -> bool:
        """
        Check if current theme is dark mode
        
        Returns:
            True if dark mode is active
        """
        return self.current_theme == "dark"
    
    def _save_theme_preference(self, theme_name: str) -> None:
        """
        Save theme preference to QSettings
        
        Args:
            theme_name: Theme name to save
        """
        self.settings.setValue("current_theme", theme_name)
        self.settings.sync()
    
    def _load_theme_preference(self) -> None:
        """
        Load theme preference from QSettings
        """
        saved_theme = self.settings.value("current_theme", "light")
        if saved_theme in self.themes:
            self.current_theme = saved_theme
            # Apply theme without animation on startup
            self.apply_theme(saved_theme, animated=False)
