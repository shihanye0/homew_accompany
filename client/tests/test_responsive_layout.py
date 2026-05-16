"""Unit tests for responsive layout manager."""

import sys
from pathlib import Path

# Add client/src to path
client_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(client_src))

import pytest
import time
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QTimer, QSize
from PyQt6.QtTest import QTest

from ui.utils.responsive_layout import ResponsiveLayoutManager, ResponsiveBreakpoint


@pytest.fixture
def layout_manager(qtbot):
    """Create responsive layout manager instance."""
    manager = ResponsiveLayoutManager()
    yield manager


@pytest.fixture
def test_widget(qtbot):
    """Create test widget."""
    widget = QWidget()
    widget.setGeometry(100, 100, 800, 600)
    qtbot.addWidget(widget)
    widget.show()
    return widget


class TestResponsiveBreakpoint:
    """Test suite for ResponsiveBreakpoint class."""
    
    def test_breakpoint_creation(self):
        """Test breakpoint creation with valid parameters."""
        breakpoint = ResponsiveBreakpoint(
            name="test",
            min_width=768,
            max_width=1023,
            layout_config={"columns": 2}
        )
        
        assert breakpoint.name == "test"
        assert breakpoint.min_width == 768
        assert breakpoint.max_width == 1023
        assert breakpoint.layout_config == {"columns": 2}
    
    def test_breakpoint_matches_within_range(self):
        """Test breakpoint matches width within range."""
        breakpoint = ResponsiveBreakpoint(
            name="tablet",
            min_width=768,
            max_width=1023,
            layout_config={}
        )
        
        assert breakpoint.matches(768)  # Min boundary
        assert breakpoint.matches(900)  # Middle
        assert breakpoint.matches(1023)  # Max boundary
    
    def test_breakpoint_does_not_match_outside_range(self):
        """Test breakpoint does not match width outside range."""
        breakpoint = ResponsiveBreakpoint(
            name="tablet",
            min_width=768,
            max_width=1023,
            layout_config={}
        )
        
        assert not breakpoint.matches(767)  # Below min
        assert not breakpoint.matches(1024)  # Above max
    
    def test_breakpoint_unbounded_max(self):
        """Test breakpoint with unbounded max width."""
        breakpoint = ResponsiveBreakpoint(
            name="wide",
            min_width=1920,
            max_width=None,
            layout_config={}
        )
        
        assert breakpoint.matches(1920)  # Min boundary
        assert breakpoint.matches(2560)  # Above min
        assert breakpoint.matches(10000)  # Very large width


class TestResponsiveLayoutManager:
    """Test suite for ResponsiveLayoutManager class."""
    
    def test_initialization(self, layout_manager):
        """Test layout manager initializes correctly."""
        assert layout_manager is not None
        assert len(layout_manager.breakpoints) == 4  # Default breakpoints
        assert layout_manager.current_breakpoint is None
    
    def test_default_breakpoints_exist(self, layout_manager):
        """Test default breakpoints are created."""
        breakpoint_names = [bp.name for bp in layout_manager.breakpoints]
        
        assert "mobile" in breakpoint_names
        assert "tablet" in breakpoint_names
        assert "desktop" in breakpoint_names
        assert "wide" in breakpoint_names
    
    def test_default_breakpoint_ranges(self, layout_manager):
        """Test default breakpoint ranges are correct."""
        mobile = next(bp for bp in layout_manager.breakpoints if bp.name == "mobile")
        tablet = next(bp for bp in layout_manager.breakpoints if bp.name == "tablet")
        desktop = next(bp for bp in layout_manager.breakpoints if bp.name == "desktop")
        wide = next(bp for bp in layout_manager.breakpoints if bp.name == "wide")
        
        # Mobile: < 1024px
        assert mobile.min_width == 0
        assert mobile.max_width == 1023
        
        # Tablet: 1024-1439px
        assert tablet.min_width == 1024
        assert tablet.max_width == 1439
        
        # Desktop: 1440-1919px
        assert desktop.min_width == 1440
        assert desktop.max_width == 1919
        
        # Wide: >= 1920px
        assert wide.min_width == 1920
        assert wide.max_width is None
    
    def test_add_breakpoint(self, layout_manager):
        """Test adding custom breakpoint."""
        initial_count = len(layout_manager.breakpoints)
        
        custom_breakpoint = ResponsiveBreakpoint(
            name="custom",
            min_width=2000,
            max_width=2500,
            layout_config={"columns": 5}
        )
        
        layout_manager.add_breakpoint(custom_breakpoint)
        
        assert len(layout_manager.breakpoints) == initial_count + 1
        assert custom_breakpoint in layout_manager.breakpoints
    
    def test_breakpoints_sorted_by_min_width(self, layout_manager):
        """Test breakpoints are sorted by min_width."""
        # Add breakpoint with lower min_width
        custom_breakpoint = ResponsiveBreakpoint(
            name="custom",
            min_width=500,
            max_width=600,
            layout_config={}
        )
        
        layout_manager.add_breakpoint(custom_breakpoint)
        
        # Check sorting
        min_widths = [bp.min_width for bp in layout_manager.breakpoints]
        assert min_widths == sorted(min_widths)
    
    def test_get_current_breakpoint_mobile(self, layout_manager):
        """Test get_current_breakpoint returns mobile for small widths."""
        breakpoint = layout_manager.get_current_breakpoint(500)
        
        assert breakpoint is not None
        assert breakpoint.name == "mobile"
    
    def test_get_current_breakpoint_tablet(self, layout_manager):
        """Test get_current_breakpoint returns tablet for medium widths."""
        breakpoint = layout_manager.get_current_breakpoint(1200)
        
        assert breakpoint is not None
        assert breakpoint.name == "tablet"
    
    def test_get_current_breakpoint_desktop(self, layout_manager):
        """Test get_current_breakpoint returns desktop for large widths."""
        breakpoint = layout_manager.get_current_breakpoint(1600)
        
        assert breakpoint is not None
        assert breakpoint.name == "desktop"
    
    def test_get_current_breakpoint_wide(self, layout_manager):
        """Test get_current_breakpoint returns wide for very large widths."""
        breakpoint = layout_manager.get_current_breakpoint(2560)
        
        assert breakpoint is not None
        assert breakpoint.name == "wide"
    
    def test_get_current_breakpoint_boundary_values(self, layout_manager):
        """Test breakpoint determination at boundary values."""
        # Test exact boundaries
        assert layout_manager.get_current_breakpoint(1023).name == "mobile"
        assert layout_manager.get_current_breakpoint(1024).name == "tablet"
        assert layout_manager.get_current_breakpoint(1439).name == "tablet"
        assert layout_manager.get_current_breakpoint(1440).name == "desktop"
        assert layout_manager.get_current_breakpoint(1919).name == "desktop"
        assert layout_manager.get_current_breakpoint(1920).name == "wide"
    
    def test_apply_layout_updates_current_breakpoint(self, qtbot, layout_manager, test_widget):
        """Test apply_layout updates current_breakpoint."""
        assert layout_manager.current_breakpoint is None
        
        layout_manager.apply_layout(test_widget, 1600)
        
        assert layout_manager.current_breakpoint is not None
        assert layout_manager.current_breakpoint.name == "desktop"
    
    def test_apply_layout_emits_signals(self, qtbot, layout_manager, test_widget):
        """Test apply_layout emits appropriate signals."""
        breakpoint_changed_signals = []
        layout_applied_signals = []
        
        layout_manager.breakpoint_changed.connect(
            lambda old, new: breakpoint_changed_signals.append((old, new))
        )
        layout_manager.layout_applied.connect(
            lambda name: layout_applied_signals.append(name)
        )
        
        # First application
        layout_manager.apply_layout(test_widget, 1600)
        
        assert len(breakpoint_changed_signals) == 1
        assert breakpoint_changed_signals[0] == ("none", "desktop")
        assert len(layout_applied_signals) == 1
        assert layout_applied_signals[0] == "desktop"
    
    def test_apply_layout_no_signal_when_same_breakpoint(self, qtbot, layout_manager, test_widget):
        """Test apply_layout does not emit breakpoint_changed when breakpoint unchanged."""
        breakpoint_changed_signals = []
        
        layout_manager.breakpoint_changed.connect(
            lambda old, new: breakpoint_changed_signals.append((old, new))
        )
        
        # First application
        layout_manager.apply_layout(test_widget, 1600)
        assert len(breakpoint_changed_signals) == 1
        
        # Second application with same breakpoint
        layout_manager.apply_layout(test_widget, 1650)
        assert len(breakpoint_changed_signals) == 1  # No new signal
    
    def test_apply_layout_signal_when_breakpoint_changes(self, qtbot, layout_manager, test_widget):
        """Test apply_layout emits signal when breakpoint changes."""
        breakpoint_changed_signals = []
        
        layout_manager.breakpoint_changed.connect(
            lambda old, new: breakpoint_changed_signals.append((old, new))
        )
        
        # First application
        layout_manager.apply_layout(test_widget, 1600)
        assert len(breakpoint_changed_signals) == 1
        
        # Second application with different breakpoint
        layout_manager.apply_layout(test_widget, 2000)
        assert len(breakpoint_changed_signals) == 2
        assert breakpoint_changed_signals[1] == ("desktop", "wide")
    
    def test_apply_layout_sets_widget_property(self, qtbot, layout_manager, test_widget):
        """Test apply_layout sets responsive_config property on widget."""
        layout_manager.apply_layout(test_widget, 1600)
        
        config = test_widget.property("responsive_config")
        assert config is not None
        assert isinstance(config, dict)
        assert "columns" in config
        assert "spacing" in config
        assert "font_scale" in config
    
    def test_apply_layout_with_callback(self, qtbot, layout_manager, test_widget):
        """Test apply_layout calls on_complete callback."""
        callback_called = []
        
        def on_complete():
            callback_called.append(True)
        
        layout_manager.apply_layout(test_widget, 1600, on_complete=on_complete)
        
        assert len(callback_called) == 1
    
    def test_apply_layout_handles_none_widget(self, layout_manager):
        """Test apply_layout handles None widget gracefully."""
        # Should not raise exception
        layout_manager.apply_layout(None, 1600)
        
        # Current breakpoint should not be set
        assert layout_manager.current_breakpoint is None
    
    def test_apply_layout_handles_invalid_width(self, qtbot, layout_manager, test_widget):
        """Test apply_layout handles invalid width gracefully."""
        # Should not raise exception
        layout_manager.apply_layout(test_widget, 0)
        layout_manager.apply_layout(test_widget, -100)
        
        # Current breakpoint should not be set
        assert layout_manager.current_breakpoint is None
    
    def test_apply_layout_debounced_delays_execution(self, qtbot, layout_manager, test_widget):
        """Test apply_layout_debounced delays execution."""
        layout_applied_signals = []
        
        layout_manager.layout_applied.connect(
            lambda name: layout_applied_signals.append(name)
        )
        
        # Call debounced method
        layout_manager.apply_layout_debounced(test_widget, 1600)
        
        # Should not be applied immediately
        assert len(layout_applied_signals) == 0
        
        # Wait for debounce timer (100ms)
        qtbot.wait(150)
        
        # Should be applied now
        assert len(layout_applied_signals) == 1
    
    def test_apply_layout_debounced_cancels_previous(self, qtbot, layout_manager, test_widget):
        """Test apply_layout_debounced cancels previous pending application."""
        layout_applied_signals = []
        
        layout_manager.layout_applied.connect(
            lambda name: layout_applied_signals.append(name)
        )
        
        # Call debounced method multiple times rapidly
        layout_manager.apply_layout_debounced(test_widget, 1200)  # tablet
        qtbot.wait(50)
        layout_manager.apply_layout_debounced(test_widget, 1600)  # desktop
        qtbot.wait(50)
        layout_manager.apply_layout_debounced(test_widget, 2000)  # wide
        
        # Wait for debounce timer
        qtbot.wait(150)
        
        # Should only apply the last one
        assert len(layout_applied_signals) == 1
        assert layout_applied_signals[0] == "wide"
    
    def test_calculate_responsive_value_mobile(self, layout_manager):
        """Test calculate_responsive_value for mobile breakpoint."""
        # Set current breakpoint to mobile
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(500)
        
        base_value = 100.0
        scaled_value = layout_manager.calculate_responsive_value(base_value)
        
        # Mobile scale is 0.9
        assert abs(scaled_value - 90.0) < 0.01
    
    def test_calculate_responsive_value_tablet(self, layout_manager):
        """Test calculate_responsive_value for tablet breakpoint."""
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(1200)
        
        base_value = 100.0
        scaled_value = layout_manager.calculate_responsive_value(base_value)
        
        # Tablet scale is 0.95
        assert abs(scaled_value - 95.0) < 0.01
    
    def test_calculate_responsive_value_desktop(self, layout_manager):
        """Test calculate_responsive_value for desktop breakpoint."""
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(1600)
        
        base_value = 100.0
        scaled_value = layout_manager.calculate_responsive_value(base_value)
        
        # Desktop scale is 1.0
        assert abs(scaled_value - 100.0) < 0.01
    
    def test_calculate_responsive_value_wide(self, layout_manager):
        """Test calculate_responsive_value for wide breakpoint."""
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(2000)
        
        base_value = 100.0
        scaled_value = layout_manager.calculate_responsive_value(base_value)
        
        # Wide scale is 1.1
        assert abs(scaled_value - 110.0) < 0.01
    
    def test_calculate_responsive_value_with_breakpoint_name(self, layout_manager):
        """Test calculate_responsive_value with explicit breakpoint name."""
        # Don't set current breakpoint
        base_value = 100.0
        
        # Calculate for specific breakpoint
        scaled_value = layout_manager.calculate_responsive_value(base_value, "mobile")
        assert abs(scaled_value - 90.0) < 0.01
        
        scaled_value = layout_manager.calculate_responsive_value(base_value, "wide")
        assert abs(scaled_value - 110.0) < 0.01
    
    def test_calculate_responsive_value_no_breakpoint(self, layout_manager):
        """Test calculate_responsive_value returns base value when no breakpoint."""
        # No current breakpoint set
        base_value = 100.0
        scaled_value = layout_manager.calculate_responsive_value(base_value)
        
        assert scaled_value == base_value
    
    def test_calculate_responsive_value_invalid_breakpoint_name(self, layout_manager):
        """Test calculate_responsive_value with invalid breakpoint name."""
        base_value = 100.0
        scaled_value = layout_manager.calculate_responsive_value(base_value, "invalid")
        
        # Should return base value
        assert scaled_value == base_value
    
    def test_get_breakpoint_config(self, layout_manager):
        """Test get_breakpoint_config returns correct configuration."""
        config = layout_manager.get_breakpoint_config("desktop")
        
        assert config is not None
        assert config["columns"] == 3
        assert config["spacing"] == 20
        assert config["font_scale"] == 1.0
        assert config["compact"] is False
    
    def test_get_breakpoint_config_invalid_name(self, layout_manager):
        """Test get_breakpoint_config returns None for invalid name."""
        config = layout_manager.get_breakpoint_config("invalid")
        
        assert config is None
    
    def test_is_mobile(self, layout_manager):
        """Test is_mobile helper method."""
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(500)
        assert layout_manager.is_mobile() is True
        
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(1600)
        assert layout_manager.is_mobile() is False
    
    def test_is_tablet(self, layout_manager):
        """Test is_tablet helper method."""
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(1200)
        assert layout_manager.is_tablet() is True
        
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(1600)
        assert layout_manager.is_tablet() is False
    
    def test_is_desktop(self, layout_manager):
        """Test is_desktop helper method."""
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(1600)
        assert layout_manager.is_desktop() is True
        
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(2000)
        assert layout_manager.is_desktop() is False
    
    def test_is_wide(self, layout_manager):
        """Test is_wide helper method."""
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(2000)
        assert layout_manager.is_wide() is True
        
        layout_manager.current_breakpoint = layout_manager.get_current_breakpoint(1600)
        assert layout_manager.is_wide() is False
    
    def test_layout_adaptation_timing(self, qtbot, layout_manager, test_widget):
        """Test layout adaptation completes within 300ms."""
        start_time = time.time()
        
        layout_manager.apply_layout(test_widget, 1600, animated=True)
        
        # Wait a bit for any animations
        qtbot.wait(350)
        
        elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Should complete within 300ms + some tolerance
        assert elapsed_time < 400, f"Layout adaptation took {elapsed_time}ms, expected < 400ms"
    
    def test_resize_event_debouncing_timing(self, qtbot, layout_manager, test_widget):
        """Test resize events are debounced to max 1 per 100ms."""
        layout_applied_count = []
        
        layout_manager.layout_applied.connect(
            lambda name: layout_applied_count.append(name)
        )
        
        # Simulate rapid resize events
        for i in range(10):
            layout_manager.apply_layout_debounced(test_widget, 1600 + i * 10)
            qtbot.wait(20)  # 20ms between calls
        
        # Wait for debounce timer
        qtbot.wait(150)
        
        # Should only apply once (debounced)
        assert len(layout_applied_count) == 1
    
    def test_multiple_widgets_independent(self, qtbot, layout_manager):
        """Test multiple widgets can have independent layouts."""
        widget1 = QWidget()
        widget2 = QWidget()
        qtbot.addWidget(widget1)
        qtbot.addWidget(widget2)
        
        # Apply different layouts
        layout_manager.apply_layout(widget1, 1200)  # tablet
        layout_manager.apply_layout(widget2, 2000)  # wide
        
        # Check widget properties
        config1 = widget1.property("responsive_config")
        config2 = widget2.property("responsive_config")
        
        assert config1["columns"] == 2  # tablet
        assert config2["columns"] == 4  # wide
    
    def test_layout_config_values(self, layout_manager):
        """Test layout configurations have expected values."""
        mobile_config = layout_manager.get_breakpoint_config("mobile")
        assert mobile_config["columns"] == 1
        assert mobile_config["spacing"] == 10
        assert mobile_config["font_scale"] == 0.9
        assert mobile_config["compact"] is True
        
        tablet_config = layout_manager.get_breakpoint_config("tablet")
        assert tablet_config["columns"] == 2
        assert tablet_config["spacing"] == 15
        assert tablet_config["font_scale"] == 0.95
        assert tablet_config["compact"] is False
        
        desktop_config = layout_manager.get_breakpoint_config("desktop")
        assert desktop_config["columns"] == 3
        assert desktop_config["spacing"] == 20
        assert desktop_config["font_scale"] == 1.0
        assert desktop_config["compact"] is False
        
        wide_config = layout_manager.get_breakpoint_config("wide")
        assert wide_config["columns"] == 4
        assert wide_config["spacing"] == 25
        assert wide_config["font_scale"] == 1.1
        assert wide_config["compact"] is False
    
    def test_font_scale_progression(self, layout_manager):
        """Test font scaling follows mobile-first progression."""
        mobile_scale = layout_manager.get_breakpoint_config("mobile")["font_scale"]
        tablet_scale = layout_manager.get_breakpoint_config("tablet")["font_scale"]
        desktop_scale = layout_manager.get_breakpoint_config("desktop")["font_scale"]
        wide_scale = layout_manager.get_breakpoint_config("wide")["font_scale"]
        
        # Should be progressively larger
        assert mobile_scale <= tablet_scale <= desktop_scale <= wide_scale
        
        # Specific values
        assert mobile_scale == 0.9
        assert tablet_scale == 0.95
        assert desktop_scale == 1.0
        assert wide_scale == 1.1
