"""Unit tests for theme manager."""

import sys
from pathlib import Path

# Add client/src to path
client_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(client_src))

import pytest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QSettings

from ui.utils.theme_manager import ThemeManager, ThemeConfig


@pytest.fixture
def theme_manager(qapp):
    """Create theme manager instance."""
    # Clear any existing settings
    settings = QSettings("HomeworkAccompany", "ThemePreferences")
    settings.clear()
    settings.sync()
    
    manager = ThemeManager()
    yield manager
    
    # Cleanup
    settings.clear()
    settings.sync()


@pytest.fixture
def custom_theme():
    """Create a custom theme configuration."""
    return ThemeConfig(
        name="custom",
        colors={
            "primary": "#ff0000",
            "background": "#f0f0f0",
            "text": "#333333"
        },
        fonts={
            "default": "Arial, sans-serif"
        },
        spacing={
            "sm": 8,
            "md": 16
        }
    )


class TestThemeConfig:
    """Test suite for ThemeConfig class."""
    
    def test_theme_config_initialization(self):
        """Test theme config initializes correctly."""
        config = ThemeConfig(
            name="test",
            colors={"primary": "#1890ff"},
            fonts={"default": "Arial"},
            spacing={"sm": 8}
        )
        
        assert config.name == "test"
        assert config.colors["primary"] == "#1890ff"
        assert config.fonts["default"] == "Arial"
        assert config.spacing["sm"] == 8
    
    def test_theme_config_default_values(self):
        """Test theme config with default values."""
        config = ThemeConfig(name="minimal")
        
        assert config.name == "minimal"
        assert config.colors == {}
        assert config.fonts == {}
        assert config.spacing == {}
    
    def test_to_stylesheet_generates_valid_css(self):
        """Test stylesheet generation produces valid CSS."""
        config = ThemeConfig(
            name="test",
            colors={
                "primary": "#1890ff",
                "background": "#ffffff",
                "text": "#000000"
            }
        )
        
        stylesheet = config.to_stylesheet()
        
        assert stylesheet is not None
        assert isinstance(stylesheet, str)
        assert len(stylesheet) > 0
        assert "#1890ff" in stylesheet
        assert "#ffffff" in stylesheet
        assert "#000000" in stylesheet
    
    def test_to_stylesheet_includes_all_widget_types(self):
        """Test stylesheet includes all common widget types."""
        config = ThemeConfig(
            name="test",
            colors={"primary": "#1890ff", "background": "#ffffff", "text": "#000000"}
        )
        
        stylesheet = config.to_stylesheet()
        
        # Check for common widget types
        assert "QWidget" in stylesheet
        assert "QPushButton" in stylesheet
        assert "QLabel" in stylesheet
        assert "QLineEdit" in stylesheet
        assert "QTextEdit" in stylesheet
        assert "QComboBox" in stylesheet
        assert "QGroupBox" in stylesheet
        assert "QMenuBar" in stylesheet
        assert "QMenu" in stylesheet
        assert "QScrollBar" in stylesheet
        assert "QTabWidget" in stylesheet
        assert "QDialog" in stylesheet
    
    def test_to_stylesheet_uses_default_colors(self):
        """Test stylesheet uses default colors when not specified."""
        config = ThemeConfig(name="minimal", colors={})
        
        stylesheet = config.to_stylesheet()
        
        # Should use default colors
        assert "#ffffff" in stylesheet  # Default background
        assert "#000000" in stylesheet  # Default text
        assert "#1890ff" in stylesheet  # Default primary
    
    def test_get_color_returns_correct_value(self):
        """Test get_color returns correct color value."""
        config = ThemeConfig(
            name="test",
            colors={"primary": "#1890ff", "secondary": "#52c41a"}
        )
        
        assert config.get_color("primary") == "#1890ff"
        assert config.get_color("secondary") == "#52c41a"
    
    def test_get_color_returns_default_for_missing_key(self):
        """Test get_color returns default for missing key."""
        config = ThemeConfig(name="test", colors={})
        
        assert config.get_color("nonexistent") == "#000000"
        assert config.get_color("missing", "#ff0000") == "#ff0000"


class TestThemeManager:
    """Test suite for ThemeManager class."""
    
    def test_initialization(self, theme_manager):
        """Test theme manager initializes correctly."""
        assert theme_manager is not None
        assert len(theme_manager.themes) >= 2  # At least light and dark
        assert "light" in theme_manager.themes
        assert "dark" in theme_manager.themes
        assert theme_manager.current_theme in ["light", "dark"]
    
    def test_default_themes_exist(self, theme_manager):
        """Test default light and dark themes are registered."""
        light_theme = theme_manager.get_theme("light")
        dark_theme = theme_manager.get_theme("dark")
        
        assert light_theme is not None
        assert dark_theme is not None
        assert light_theme.name == "light"
        assert dark_theme.name == "dark"
    
    def test_light_theme_colors(self, theme_manager):
        """Test light theme has correct colors."""
        light_theme = theme_manager.get_theme("light")
        
        assert light_theme.colors["primary"] == "#1890ff"
        assert light_theme.colors["background"] == "#ffffff"
        assert light_theme.colors["text"] == "#000000"
        assert light_theme.colors["surface"] == "#fafafa"
    
    def test_dark_theme_colors(self, theme_manager):
        """Test dark theme has correct colors."""
        dark_theme = theme_manager.get_theme("dark")
        
        assert dark_theme.colors["primary"] == "#177ddc"
        assert dark_theme.colors["background"] == "#1f1f1f"
        assert dark_theme.colors["text"] == "#ffffff"
        assert dark_theme.colors["surface"] == "#2a2a2a"
    
    def test_register_theme(self, theme_manager, custom_theme):
        """Test registering a custom theme."""
        theme_manager.register_theme("custom", custom_theme)
        
        assert "custom" in theme_manager.themes
        retrieved_theme = theme_manager.get_theme("custom")
        assert retrieved_theme is not None
        assert retrieved_theme.name == "custom"
        assert retrieved_theme.colors["primary"] == "#ff0000"
    
    def test_apply_theme_changes_current_theme(self, theme_manager, qapp):
        """Test applying theme changes current theme."""
        initial_theme = theme_manager.current_theme
        
        # Apply opposite theme
        new_theme = "dark" if initial_theme == "light" else "light"
        theme_manager.apply_theme(new_theme, animated=False)
        
        assert theme_manager.current_theme == new_theme
    
    def test_apply_theme_updates_application_stylesheet(self, theme_manager, qapp):
        """Test applying theme updates application stylesheet."""
        theme_manager.apply_theme("light", animated=False)
        
        app = QApplication.instance()
        stylesheet = app.styleSheet()
        
        assert stylesheet is not None
        assert len(stylesheet) > 0
        # Light theme colors should be in stylesheet
        assert "#ffffff" in stylesheet or "#FFFFFF" in stylesheet
    
    def test_apply_theme_emits_signals(self, theme_manager, qapp):
        """Test applying theme emits correct signals."""
        theme_changed_signals = []
        theme_applied_signals = []
        
        theme_manager.theme_changed.connect(
            lambda old, new: theme_changed_signals.append((old, new))
        )
        theme_manager.theme_applied.connect(
            lambda name: theme_applied_signals.append(name)
        )
        
        initial_theme = theme_manager.current_theme
        new_theme = "dark" if initial_theme == "light" else "light"
        
        theme_manager.apply_theme(new_theme, animated=False)
        
        assert len(theme_changed_signals) == 1
        assert theme_changed_signals[0] == (initial_theme, new_theme)
        assert len(theme_applied_signals) == 1
        assert theme_applied_signals[0] == new_theme
    
    def test_apply_theme_calls_completion_callback(self, theme_manager, qapp):
        """Test applying theme calls completion callback."""
        callback_called = []
        
        def on_complete():
            callback_called.append(True)
        
        theme_manager.apply_theme("dark", animated=False, on_complete=on_complete)
        
        assert len(callback_called) == 1
    
    def test_apply_nonexistent_theme_does_nothing(self, theme_manager, qapp):
        """Test applying nonexistent theme does nothing."""
        initial_theme = theme_manager.current_theme
        
        theme_manager.apply_theme("nonexistent", animated=False)
        
        # Theme should not change
        assert theme_manager.current_theme == initial_theme
    
    def test_apply_same_theme_does_nothing(self, theme_manager, qapp):
        """Test applying same theme does nothing."""
        theme_manager.apply_theme("light", animated=False)
        
        theme_changed_signals = []
        theme_manager.theme_changed.connect(
            lambda old, new: theme_changed_signals.append((old, new))
        )
        
        # Apply same theme again
        theme_manager.apply_theme("light", animated=False)
        
        # No signals should be emitted
        assert len(theme_changed_signals) == 0
    
    def test_toggle_dark_mode_switches_themes(self, theme_manager, qapp):
        """Test toggle_dark_mode switches between light and dark."""
        theme_manager.apply_theme("light", animated=False)
        assert theme_manager.current_theme == "light"
        
        theme_manager.toggle_dark_mode()
        assert theme_manager.current_theme == "dark"
        
        theme_manager.toggle_dark_mode()
        assert theme_manager.current_theme == "light"
    
    def test_get_current_theme_returns_correct_config(self, theme_manager):
        """Test get_current_theme returns correct configuration."""
        theme_manager.apply_theme("light", animated=False)
        
        current_config = theme_manager.get_current_theme()
        
        assert current_config is not None
        assert current_config.name == "light"
        assert current_config.colors["primary"] == "#1890ff"
    
    def test_get_theme_returns_correct_config(self, theme_manager):
        """Test get_theme returns correct configuration."""
        light_config = theme_manager.get_theme("light")
        dark_config = theme_manager.get_theme("dark")
        
        assert light_config is not None
        assert dark_config is not None
        assert light_config.name == "light"
        assert dark_config.name == "dark"
    
    def test_get_theme_returns_none_for_nonexistent(self, theme_manager):
        """Test get_theme returns None for nonexistent theme."""
        config = theme_manager.get_theme("nonexistent")
        assert config is None
    
    def test_is_dark_mode_returns_correct_value(self, theme_manager, qapp):
        """Test is_dark_mode returns correct boolean."""
        theme_manager.apply_theme("light", animated=False)
        assert theme_manager.is_dark_mode() is False
        
        theme_manager.apply_theme("dark", animated=False)
        assert theme_manager.is_dark_mode() is True
    
    def test_theme_persistence_saves_preference(self, theme_manager, qapp):
        """Test theme preference is saved to QSettings."""
        theme_manager.apply_theme("dark", animated=False)
        
        # Check QSettings
        settings = QSettings("HomeworkAccompany", "ThemePreferences")
        saved_theme = settings.value("current_theme")
        
        assert saved_theme == "dark"
    
    def test_theme_persistence_loads_preference(self, qapp):
        """Test theme preference is loaded from QSettings."""
        # Save a preference
        settings = QSettings("HomeworkAccompany", "ThemePreferences")
        settings.setValue("current_theme", "dark")
        settings.sync()
        
        # Create new theme manager (should load preference)
        manager = ThemeManager()
        
        assert manager.current_theme == "dark"
        
        # Cleanup
        settings.clear()
        settings.sync()
    
    def test_theme_persistence_defaults_to_light(self, qapp):
        """Test theme defaults to light when no preference saved."""
        # Clear any existing settings
        settings = QSettings("HomeworkAccompany", "ThemePreferences")
        settings.clear()
        settings.sync()
        
        # Create new theme manager
        manager = ThemeManager()
        
        assert manager.current_theme == "light"
        
        # Cleanup
        settings.clear()
        settings.sync()
    
    def test_theme_restoration_on_startup(self, qapp):
        """Test theme is restored on application startup."""
        # Save dark theme preference
        settings = QSettings("HomeworkAccompany", "ThemePreferences")
        settings.setValue("current_theme", "dark")
        settings.sync()
        
        # Create new theme manager
        manager = ThemeManager()
        
        # Should restore dark theme
        assert manager.current_theme == "dark"
        
        # Application stylesheet should be applied
        app = QApplication.instance()
        stylesheet = app.styleSheet()
        assert stylesheet is not None
        assert len(stylesheet) > 0
        
        # Cleanup
        settings.clear()
        settings.sync()
    
    def test_stylesheet_generation_consistency(self, theme_manager):
        """Test stylesheet generation is consistent."""
        light_theme = theme_manager.get_theme("light")
        
        stylesheet1 = light_theme.to_stylesheet()
        stylesheet2 = light_theme.to_stylesheet()
        
        assert stylesheet1 == stylesheet2
    
    def test_theme_colors_are_valid_hex(self, theme_manager):
        """Test all theme colors are valid hex codes."""
        import re
        hex_pattern = re.compile(r'^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$')
        
        for theme_name in ["light", "dark"]:
            theme = theme_manager.get_theme(theme_name)
            for color_name, color_value in theme.colors.items():
                assert hex_pattern.match(color_value), \
                    f"Invalid hex color in {theme_name} theme: {color_name}={color_value}"
    
    def test_multiple_theme_switches(self, theme_manager, qapp):
        """Test multiple theme switches work correctly."""
        # Switch multiple times
        for _ in range(3):
            theme_manager.apply_theme("light", animated=False)
            assert theme_manager.current_theme == "light"
            
            theme_manager.apply_theme("dark", animated=False)
            assert theme_manager.current_theme == "dark"
        
        # Final state should be dark
        assert theme_manager.current_theme == "dark"
    
    def test_theme_manager_signals_are_defined(self, theme_manager):
        """Test theme manager has required signals."""
        assert hasattr(theme_manager, 'theme_changed')
        assert hasattr(theme_manager, 'theme_applied')
    
    def test_custom_theme_registration_and_application(self, theme_manager, custom_theme, qapp):
        """Test registering and applying custom theme."""
        theme_manager.register_theme("custom", custom_theme)
        theme_manager.apply_theme("custom", animated=False)
        
        assert theme_manager.current_theme == "custom"
        
        current_config = theme_manager.get_current_theme()
        assert current_config.name == "custom"
        assert current_config.colors["primary"] == "#ff0000"
    
    def test_theme_fonts_configuration(self, theme_manager):
        """Test theme fonts are configured correctly."""
        light_theme = theme_manager.get_theme("light")
        dark_theme = theme_manager.get_theme("dark")
        
        assert "default" in light_theme.fonts
        assert "monospace" in light_theme.fonts
        assert "default" in dark_theme.fonts
        assert "monospace" in dark_theme.fonts
    
    def test_theme_spacing_configuration(self, theme_manager):
        """Test theme spacing is configured correctly."""
        light_theme = theme_manager.get_theme("light")
        dark_theme = theme_manager.get_theme("dark")
        
        assert "xs" in light_theme.spacing
        assert "sm" in light_theme.spacing
        assert "md" in light_theme.spacing
        assert "lg" in light_theme.spacing
        assert "xl" in light_theme.spacing
        
        assert light_theme.spacing["xs"] == 4
        assert light_theme.spacing["sm"] == 8
        assert light_theme.spacing["md"] == 16
        assert light_theme.spacing["lg"] == 24
        assert light_theme.spacing["xl"] == 32
    
    def test_theme_has_all_required_colors(self, theme_manager):
        """Test themes have all required color properties."""
        required_colors = [
            "primary", "background", "text", "surface",
            "border", "input_bg", "button_text"
        ]
        
        for theme_name in ["light", "dark"]:
            theme = theme_manager.get_theme(theme_name)
            for color_key in required_colors:
                assert color_key in theme.colors, \
                    f"Missing required color '{color_key}' in {theme_name} theme"
    
    def test_theme_state_colors(self, theme_manager):
        """Test themes have state colors (hover, active, disabled)."""
        state_colors = [
            "primary_hover", "primary_active", "disabled",
            "text_disabled", "scrollbar_hover"
        ]
        
        for theme_name in ["light", "dark"]:
            theme = theme_manager.get_theme(theme_name)
            for color_key in state_colors:
                assert color_key in theme.colors, \
                    f"Missing state color '{color_key}' in {theme_name} theme"
    
    def test_theme_semantic_colors(self, theme_manager):
        """Test themes have semantic colors (error, warning, success, info)."""
        semantic_colors = ["error", "warning", "success", "info"]
        
        for theme_name in ["light", "dark"]:
            theme = theme_manager.get_theme(theme_name)
            for color_key in semantic_colors:
                assert color_key in theme.colors, \
                    f"Missing semantic color '{color_key}' in {theme_name} theme"
    
    def test_animated_parameter_is_respected(self, theme_manager, qapp):
        """Test animated parameter is passed correctly."""
        # This test verifies the parameter is accepted
        # Actual animation testing would require more complex setup
        theme_manager.apply_theme("dark", animated=True)
        assert theme_manager.current_theme == "dark"
        
        theme_manager.apply_theme("light", animated=False)
        assert theme_manager.current_theme == "light"
    
    def test_theme_manager_cleanup(self, theme_manager, qapp):
        """Test theme manager can be cleaned up properly."""
        # Apply theme
        theme_manager.apply_theme("dark", animated=False)
        
        # Connect a test handler
        test_handler = lambda *args: None
        theme_manager.theme_changed.connect(test_handler)
        theme_manager.theme_applied.connect(test_handler)
        
        # Disconnect specific handlers
        theme_manager.theme_changed.disconnect(test_handler)
        theme_manager.theme_applied.disconnect(test_handler)
        
        # Should not raise errors
        assert True
