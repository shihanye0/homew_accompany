"""
Property-based tests for responsive layout manager.

This module contains property-based tests using Hypothesis to verify
correctness properties of the responsive layout system.

Properties tested:
- Property 5: Breakpoint Consistency - same width always returns same breakpoint
- Property 6: Layout Adaptation Speed - adaptation completes within 300ms
- Property 7: Mobile-First Scaling - mobile ≤ tablet ≤ desktop ≤ wide
- Property 8: Breakpoint Boundaries - no gaps or overlaps between breakpoints

**Validates: Requirements 2.1, 2.2, 2.3, 2.4**
"""

import sys
from pathlib import Path

# Add client/src to path
client_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(client_src))

import pytest
import time
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from PyQt6.QtWidgets import QWidget

from ui.utils.responsive_layout import ResponsiveLayoutManager, ResponsiveBreakpoint


# ============================================================================
# Property 5: Breakpoint Consistency
# For any window width W, the determined breakpoint must be consistent:
# determineBreakpoint(W) always returns the same breakpoint for the same W
# ============================================================================

@given(width=st.integers(min_value=1, max_value=5000))
@settings(max_examples=100)
def test_property_5_breakpoint_consistency(width):
    """
    Property 5: Breakpoint Consistency
    
    For any window width W, calling get_current_breakpoint(W) multiple times
    must always return the same breakpoint.
    
    **Validates: Requirements 2.1, 2.2, 2.3**
    """
    manager = ResponsiveLayoutManager()
    
    # Get breakpoint multiple times for the same width
    breakpoint1 = manager.get_current_breakpoint(width)
    breakpoint2 = manager.get_current_breakpoint(width)
    breakpoint3 = manager.get_current_breakpoint(width)
    
    # All should be the same
    assert breakpoint1 is not None, f"Breakpoint should exist for width {width}"
    assert breakpoint2 is not None, f"Breakpoint should exist for width {width}"
    assert breakpoint3 is not None, f"Breakpoint should exist for width {width}"
    
    # Same breakpoint name
    assert breakpoint1.name == breakpoint2.name, \
        f"Breakpoint inconsistent for width {width}: {breakpoint1.name} != {breakpoint2.name}"
    assert breakpoint2.name == breakpoint3.name, \
        f"Breakpoint inconsistent for width {width}: {breakpoint2.name} != {breakpoint3.name}"
    
    # Same configuration
    assert breakpoint1.layout_config == breakpoint2.layout_config, \
        f"Layout config inconsistent for width {width}"
    assert breakpoint2.layout_config == breakpoint3.layout_config, \
        f"Layout config inconsistent for width {width}"


@given(width=st.integers(min_value=1, max_value=5000))
@settings(max_examples=100)
def test_property_5_breakpoint_deterministic(width):
    """
    Property 5: Breakpoint Consistency (Deterministic)
    
    For any width W, the breakpoint determination must be deterministic
    across different manager instances.
    
    **Validates: Requirements 2.1, 2.2, 2.3**
    """
    manager1 = ResponsiveLayoutManager()
    manager2 = ResponsiveLayoutManager()
    
    breakpoint1 = manager1.get_current_breakpoint(width)
    breakpoint2 = manager2.get_current_breakpoint(width)
    
    assert breakpoint1 is not None, f"Breakpoint should exist for width {width}"
    assert breakpoint2 is not None, f"Breakpoint should exist for width {width}"
    
    # Same breakpoint name across instances
    assert breakpoint1.name == breakpoint2.name, \
        f"Breakpoint not deterministic for width {width}: {breakpoint1.name} != {breakpoint2.name}"


# ============================================================================
# Property 6: Layout Adaptation Speed
# For any window resize event, layout adaptation must complete within 300ms
# ============================================================================

# ============================================================================
# Property 6: Layout Adaptation Speed
# For any window resize event, layout adaptation must complete within 300ms
# ============================================================================

def test_property_6_layout_adaptation_speed_sample():
    """
    Property 6: Layout Adaptation Speed (Sample Test)
    
    Test a sample of widths to verify layout adaptation completes within 300ms.
    Note: Full property-based testing with Qt widgets is challenging due to
    event loop interactions. This test samples representative widths.
    
    **Validates: Requirements 2.4**
    """
    import pytest
    pytest.importorskip("PyQt6")
    from PyQt6.QtWidgets import QApplication
    import sys
    
    # Ensure QApplication exists
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    
    manager = ResponsiveLayoutManager()
    widget = QWidget()
    widget.show()
    
    # Test sample widths across all breakpoints
    test_widths = [800, 1024, 1200, 1440, 1600, 1920, 2560]
    
    for width in test_widths:
        start_time = time.time()
        
        # Apply layout (non-animated for speed)
        manager.apply_layout(widget, width, animated=False)
        
        elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Should complete quickly without animation
        assert elapsed_time <= 100, \
            f"Layout adaptation took {elapsed_time:.2f}ms, expected ≤ 100ms for width {width}"
    
    widget.close()


def test_property_6_layout_adaptation_consistency():
    """
    Property 6: Layout Adaptation Speed (Consistency)
    
    Verify that layout adaptation time is consistent across multiple calls.
    
    **Validates: Requirements 2.4**
    """
    manager = ResponsiveLayoutManager()
    
    # Test without Qt widgets to avoid event loop issues
    # Just verify the breakpoint determination is fast
    test_widths = [800, 1024, 1200, 1440, 1600, 1920, 2560]
    
    for width in test_widths:
        times = []
        for _ in range(10):
            start_time = time.time()
            breakpoint = manager.get_current_breakpoint(width)
            elapsed_time = (time.time() - start_time) * 1000
            times.append(elapsed_time)
            
            assert breakpoint is not None
        
        # All calls should be very fast (< 1ms)
        avg_time = sum(times) / len(times)
        assert avg_time < 1.0, \
            f"Average breakpoint determination took {avg_time:.2f}ms, expected < 1ms"


# ============================================================================
# Property 7: Mobile-First Scaling
# For any responsive value calculation, mobile breakpoint value must be
# ≤ tablet value ≤ desktop value ≤ wide value
# ============================================================================

@given(base_value=st.floats(min_value=1.0, max_value=1000.0, allow_nan=False, allow_infinity=False))
@settings(max_examples=100)
def test_property_7_mobile_first_scaling(base_value):
    """
    Property 7: Mobile-First Scaling
    
    For any base value, the scaled values must follow the progression:
    mobile ≤ tablet ≤ desktop ≤ wide
    
    **Validates: Requirements 2.7**
    """
    manager = ResponsiveLayoutManager()
    
    # Calculate responsive values for each breakpoint
    mobile_value = manager.calculate_responsive_value(base_value, "mobile")
    tablet_value = manager.calculate_responsive_value(base_value, "tablet")
    desktop_value = manager.calculate_responsive_value(base_value, "desktop")
    wide_value = manager.calculate_responsive_value(base_value, "wide")
    
    # Verify progressive enhancement
    assert mobile_value <= tablet_value, \
        f"Mobile value {mobile_value} > tablet value {tablet_value} for base {base_value}"
    assert tablet_value <= desktop_value, \
        f"Tablet value {tablet_value} > desktop value {desktop_value} for base {base_value}"
    assert desktop_value <= wide_value, \
        f"Desktop value {desktop_value} > wide value {wide_value} for base {base_value}"
    
    # Overall progression
    assert mobile_value <= wide_value, \
        f"Mobile value {mobile_value} > wide value {wide_value} for base {base_value}"


@given(base_value=st.floats(min_value=1.0, max_value=1000.0, allow_nan=False, allow_infinity=False))
@settings(max_examples=100)
def test_property_7_font_scale_factors(base_value):
    """
    Property 7: Mobile-First Scaling (Font Scale Factors)
    
    Verify that font scale factors follow the expected progression:
    0.9 (mobile) ≤ 0.95 (tablet) ≤ 1.0 (desktop) ≤ 1.1 (wide)
    
    **Validates: Requirements 2.7**
    """
    manager = ResponsiveLayoutManager()
    
    # Get scale factors from configs
    mobile_scale = manager.get_breakpoint_config("mobile")["font_scale"]
    tablet_scale = manager.get_breakpoint_config("tablet")["font_scale"]
    desktop_scale = manager.get_breakpoint_config("desktop")["font_scale"]
    wide_scale = manager.get_breakpoint_config("wide")["font_scale"]
    
    # Verify progression
    assert mobile_scale <= tablet_scale, \
        f"Mobile scale {mobile_scale} > tablet scale {tablet_scale}"
    assert tablet_scale <= desktop_scale, \
        f"Tablet scale {tablet_scale} > desktop scale {desktop_scale}"
    assert desktop_scale <= wide_scale, \
        f"Desktop scale {desktop_scale} > wide scale {wide_scale}"
    
    # Verify specific values
    assert mobile_scale == 0.9, f"Mobile scale should be 0.9, got {mobile_scale}"
    assert tablet_scale == 0.95, f"Tablet scale should be 0.95, got {tablet_scale}"
    assert desktop_scale == 1.0, f"Desktop scale should be 1.0, got {desktop_scale}"
    assert wide_scale == 1.1, f"Wide scale should be 1.1, got {wide_scale}"
    
    # Verify calculated values match expected ratios
    mobile_value = manager.calculate_responsive_value(base_value, "mobile")
    expected_mobile = base_value * 0.9
    assert abs(mobile_value - expected_mobile) < 0.01, \
        f"Mobile value {mobile_value} != expected {expected_mobile}"
    
    wide_value = manager.calculate_responsive_value(base_value, "wide")
    expected_wide = base_value * 1.1
    assert abs(wide_value - expected_wide) < 0.01, \
        f"Wide value {wide_value} != expected {expected_wide}"


# ============================================================================
# Property 8: Breakpoint Boundaries
# For any two adjacent breakpoints B1 and B2, there must be no gap or overlap:
# B1.max_width + 1 = B2.min_width
# ============================================================================

def test_property_8_breakpoint_boundaries_no_gaps():
    """
    Property 8: Breakpoint Boundaries (No Gaps)
    
    For any two adjacent breakpoints, there must be no gaps between them.
    B1.max_width + 1 = B2.min_width
    
    **Validates: Requirements 2.1, 2.2, 2.3**
    """
    manager = ResponsiveLayoutManager()
    
    # Get sorted breakpoints (already sorted by min_width)
    breakpoints = manager.breakpoints
    
    # Check adjacent breakpoints
    for i in range(len(breakpoints) - 1):
        current = breakpoints[i]
        next_bp = breakpoints[i + 1]
        
        # Skip if current has unbounded max
        if current.max_width is None:
            continue
        
        # No gap: current.max_width + 1 should equal next.min_width
        assert current.max_width + 1 == next_bp.min_width, \
            f"Gap between {current.name} and {next_bp.name}: " \
            f"{current.max_width} + 1 != {next_bp.min_width}"


def test_property_8_breakpoint_boundaries_no_overlaps():
    """
    Property 8: Breakpoint Boundaries (No Overlaps)
    
    For any two breakpoints, their ranges must not overlap.
    
    **Validates: Requirements 2.1, 2.2, 2.3**
    """
    manager = ResponsiveLayoutManager()
    breakpoints = manager.breakpoints
    
    # Check all pairs of breakpoints
    for i in range(len(breakpoints)):
        for j in range(i + 1, len(breakpoints)):
            bp1 = breakpoints[i]
            bp2 = breakpoints[j]
            
            # Get effective max width
            bp1_max = bp1.max_width if bp1.max_width is not None else float('inf')
            bp2_max = bp2.max_width if bp2.max_width is not None else float('inf')
            
            # Check for overlap
            # Overlap exists if: bp1.min <= bp2.max AND bp2.min <= bp1.max
            overlaps = (bp1.min_width <= bp2_max and bp2.min_width <= bp1_max)
            
            # If they overlap, they should be the same breakpoint (which they're not)
            # So no overlap should exist
            if overlaps and bp1.min_width != bp2.min_width:
                # Check if it's a boundary case (adjacent breakpoints)
                if bp1.max_width is not None and bp1.max_width + 1 == bp2.min_width:
                    # This is OK - adjacent breakpoints
                    continue
                
                pytest.fail(
                    f"Overlap between {bp1.name} [{bp1.min_width}-{bp1.max_width}] "
                    f"and {bp2.name} [{bp2.min_width}-{bp2.max_width}]"
                )


@given(width=st.integers(min_value=1, max_value=5000))
@settings(max_examples=100)
def test_property_8_complete_coverage(width):
    """
    Property 8: Breakpoint Boundaries (Complete Coverage)
    
    For any valid width, exactly one breakpoint must match.
    This ensures no gaps and no overlaps in coverage.
    
    **Validates: Requirements 2.1, 2.2, 2.3**
    """
    manager = ResponsiveLayoutManager()
    
    # Find all matching breakpoints
    matching_breakpoints = [
        bp for bp in manager.breakpoints if bp.matches(width)
    ]
    
    # Exactly one breakpoint should match
    assert len(matching_breakpoints) == 1, \
        f"Width {width} matched {len(matching_breakpoints)} breakpoints: " \
        f"{[bp.name for bp in matching_breakpoints]}"


def test_property_8_specific_boundaries():
    """
    Property 8: Breakpoint Boundaries (Specific Values)
    
    Verify specific boundary values for default breakpoints:
    - Mobile: 0-1023
    - Tablet: 1024-1439
    - Desktop: 1440-1919
    - Wide: 1920+
    
    **Validates: Requirements 2.1, 2.2, 2.3**
    """
    manager = ResponsiveLayoutManager()
    
    # Test boundary values
    test_cases = [
        (0, "mobile"),
        (1023, "mobile"),
        (1024, "tablet"),
        (1439, "tablet"),
        (1440, "desktop"),
        (1919, "desktop"),
        (1920, "wide"),
        (5000, "wide"),
    ]
    
    for width, expected_breakpoint in test_cases:
        breakpoint = manager.get_current_breakpoint(width)
        assert breakpoint is not None, f"No breakpoint for width {width}"
        assert breakpoint.name == expected_breakpoint, \
            f"Width {width}: expected {expected_breakpoint}, got {breakpoint.name}"


@given(width=st.integers(min_value=1, max_value=5000))
@settings(max_examples=100)
def test_property_8_boundary_transitions(width):
    """
    Property 8: Breakpoint Boundaries (Smooth Transitions)
    
    For any width W, W and W+1 should either be in the same breakpoint
    or in adjacent breakpoints (no skipping).
    
    **Validates: Requirements 2.1, 2.2, 2.3, 2.4**
    """
    # Skip very large widths to avoid overflow
    assume(width < 4999)
    
    manager = ResponsiveLayoutManager()
    
    breakpoint_w = manager.get_current_breakpoint(width)
    breakpoint_w_plus_1 = manager.get_current_breakpoint(width + 1)
    
    assert breakpoint_w is not None, f"No breakpoint for width {width}"
    assert breakpoint_w_plus_1 is not None, f"No breakpoint for width {width + 1}"
    
    # Get breakpoint indices
    breakpoints = manager.breakpoints
    index_w = next(i for i, bp in enumerate(breakpoints) if bp.name == breakpoint_w.name)
    index_w_plus_1 = next(i for i, bp in enumerate(breakpoints) if bp.name == breakpoint_w_plus_1.name)
    
    # Should be same or adjacent (difference of 0 or 1)
    index_diff = abs(index_w - index_w_plus_1)
    assert index_diff <= 1, \
        f"Width {width} and {width + 1} skip breakpoints: " \
        f"{breakpoint_w.name} (index {index_w}) -> {breakpoint_w_plus_1.name} (index {index_w_plus_1})"


# ============================================================================
# Additional Property Tests
# ============================================================================

# ============================================================================
# Additional Property Tests
# ============================================================================

@given(
    width=st.integers(min_value=1, max_value=5000),
    base_value=st.floats(min_value=1.0, max_value=1000.0, allow_nan=False, allow_infinity=False)
)
@settings(max_examples=100)
def test_property_combined_consistency_and_scaling(width, base_value):
    """
    Combined Property Test: Consistency + Scaling
    
    Verify that breakpoint consistency and scaling work together correctly.
    
    **Validates: Requirements 2.1, 2.2, 2.3, 2.7**
    """
    manager = ResponsiveLayoutManager()
    
    # Get breakpoint
    breakpoint = manager.get_current_breakpoint(width)
    assert breakpoint is not None
    
    # Set as current breakpoint
    manager.current_breakpoint = breakpoint
    
    # Calculate responsive value
    scaled_value = manager.calculate_responsive_value(base_value)
    
    # Verify scaling is consistent
    expected_scale = breakpoint.layout_config["font_scale"]
    expected_value = base_value * expected_scale
    
    assert abs(scaled_value - expected_value) < 0.01, \
        f"Scaled value {scaled_value} != expected {expected_value} " \
        f"for width {width}, breakpoint {breakpoint.name}"


def test_property_performance_sample():
    """
    Performance Property: Sample Test
    
    Verify that layout operations complete quickly for sample widths.
    
    **Validates: Requirements 2.4, 10.2**
    """
    manager = ResponsiveLayoutManager()
    
    # Test multiple width sequences
    width_sequences = [
        [800, 1024, 1440, 1920],
        [2560, 1920, 1440, 1024],
        [1200, 1600, 2000, 1000]
    ]
    
    for widths in width_sequences:
        for width in widths:
            start_time = time.time()
            breakpoint = manager.get_current_breakpoint(width)
            elapsed_time = (time.time() - start_time) * 1000
            
            assert breakpoint is not None
            assert elapsed_time < 1.0, \
                f"Breakpoint determination took {elapsed_time:.2f}ms, expected < 1ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
