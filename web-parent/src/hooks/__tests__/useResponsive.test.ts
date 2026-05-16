/**
 * Unit tests for useResponsive hook
 * Tests breakpoint detection, window resize handling, and device type helpers
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act, waitFor } from '@testing-library/react';
import { 
  useResponsive, 
  useMediaQuery, 
  useOrientation, 
  useTouchDevice,
  BREAKPOINTS 
} from '../useResponsive';

describe('useResponsive', () => {
  // Store original window properties
  let originalInnerWidth: number;
  let originalInnerHeight: number;

  beforeEach(() => {
    // Save original values
    originalInnerWidth = window.innerWidth;
    originalInnerHeight = window.innerHeight;

    // Mock window dimensions
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: 1024,
    });
    Object.defineProperty(window, 'innerHeight', {
      writable: true,
      configurable: true,
      value: 768,
    });
  });

  afterEach(() => {
    // Restore original values
    Object.defineProperty(window, 'innerWidth', {
      writable: true,
      configurable: true,
      value: originalInnerWidth,
    });
    Object.defineProperty(window, 'innerHeight', {
      writable: true,
      configurable: true,
      value: originalInnerHeight,
    });
  });

  describe('Breakpoint Detection', () => {
    it('should detect mobile breakpoint for width < 768px', () => {
      window.innerWidth = 500;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('mobile');
      expect(result.current.isMobile).toBe(true);
      expect(result.current.isTablet).toBe(false);
      expect(result.current.isDesktop).toBe(false);
      expect(result.current.isWide).toBe(false);
    });

    it('should detect mobile breakpoint at edge case (767px)', () => {
      window.innerWidth = 767;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('mobile');
      expect(result.current.isMobile).toBe(true);
    });

    it('should detect tablet breakpoint for width 768px - 1023px', () => {
      window.innerWidth = 900;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('tablet');
      expect(result.current.isMobile).toBe(false);
      expect(result.current.isTablet).toBe(true);
      expect(result.current.isDesktop).toBe(false);
      expect(result.current.isWide).toBe(false);
    });

    it('should detect tablet breakpoint at lower boundary (768px)', () => {
      window.innerWidth = 768;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('tablet');
      expect(result.current.isTablet).toBe(true);
    });

    it('should detect tablet breakpoint at upper boundary (1023px)', () => {
      window.innerWidth = 1023;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('tablet');
      expect(result.current.isTablet).toBe(true);
    });

    it('should detect desktop breakpoint for width 1024px - 1919px', () => {
      window.innerWidth = 1440;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('desktop');
      expect(result.current.isMobile).toBe(false);
      expect(result.current.isTablet).toBe(false);
      expect(result.current.isDesktop).toBe(true);
      expect(result.current.isWide).toBe(false);
    });

    it('should detect desktop breakpoint at lower boundary (1024px)', () => {
      window.innerWidth = 1024;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('desktop');
      expect(result.current.isDesktop).toBe(true);
    });

    it('should detect desktop breakpoint at upper boundary (1919px)', () => {
      window.innerWidth = 1919;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('desktop');
      expect(result.current.isDesktop).toBe(true);
    });

    it('should detect wide breakpoint for width >= 1920px', () => {
      window.innerWidth = 2560;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('wide');
      expect(result.current.isMobile).toBe(false);
      expect(result.current.isTablet).toBe(false);
      expect(result.current.isDesktop).toBe(false);
      expect(result.current.isWide).toBe(true);
    });

    it('should detect wide breakpoint at lower boundary (1920px)', () => {
      window.innerWidth = 1920;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('wide');
      expect(result.current.isWide).toBe(true);
    });

    it('should return correct dimensions', () => {
      window.innerWidth = 1024;
      window.innerHeight = 768;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.dimensions.width).toBe(1024);
      expect(result.current.dimensions.height).toBe(768);
    });
  });

  describe('Window Resize Handling', () => {
    it('should update breakpoint on window resize', async () => {
      window.innerWidth = 500;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBe('mobile');

      // Simulate window resize
      act(() => {
        window.innerWidth = 1440;
        window.dispatchEvent(new Event('resize'));
      });

      // Wait for debounced update (100ms debounce)
      await waitFor(
        () => {
          expect(result.current.breakpoint).toBe('desktop');
        },
        { timeout: 200 }
      );
    });

    it('should debounce resize events', async () => {
      const { result } = renderHook(() => useResponsive());
      let updateCount = 0;
      const initialBreakpoint = result.current.breakpoint;

      // Track updates
      const checkUpdate = () => {
        if (result.current.breakpoint !== initialBreakpoint) {
          updateCount++;
        }
      };

      // Trigger multiple rapid resize events
      act(() => {
        window.innerWidth = 500;
        window.dispatchEvent(new Event('resize'));
        checkUpdate();
        
        window.innerWidth = 600;
        window.dispatchEvent(new Event('resize'));
        checkUpdate();
        
        window.innerWidth = 700;
        window.dispatchEvent(new Event('resize'));
        checkUpdate();
      });

      // Wait for debounce to settle
      await waitFor(
        () => {
          expect(result.current.breakpoint).toBe('mobile');
        },
        { timeout: 200 }
      );

      // Should only update once due to debouncing
      expect(updateCount).toBeLessThanOrEqual(1);
    });

    it('should update dimensions on resize', async () => {
      const { result } = renderHook(() => useResponsive());

      act(() => {
        window.innerWidth = 1920;
        window.innerHeight = 1080;
        window.dispatchEvent(new Event('resize'));
      });

      await waitFor(
        () => {
          expect(result.current.dimensions.width).toBe(1920);
          expect(result.current.dimensions.height).toBe(1080);
        },
        { timeout: 200 }
      );
    });

    it('should cleanup resize listener on unmount', () => {
      const removeEventListenerSpy = vi.spyOn(window, 'removeEventListener');
      const { unmount } = renderHook(() => useResponsive());

      unmount();

      expect(removeEventListenerSpy).toHaveBeenCalledWith('resize', expect.any(Function));
      removeEventListenerSpy.mockRestore();
    });
  });

  describe('Device Type Helpers', () => {
    it('should correctly identify mobile device', () => {
      window.innerWidth = 375;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.isMobile).toBe(true);
      expect(result.current.isTablet).toBe(false);
      expect(result.current.isDesktop).toBe(false);
      expect(result.current.isWide).toBe(false);
    });

    it('should correctly identify tablet device', () => {
      window.innerWidth = 800;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.isMobile).toBe(false);
      expect(result.current.isTablet).toBe(true);
      expect(result.current.isDesktop).toBe(false);
      expect(result.current.isWide).toBe(false);
    });

    it('should correctly identify desktop device', () => {
      window.innerWidth = 1440;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.isMobile).toBe(false);
      expect(result.current.isTablet).toBe(false);
      expect(result.current.isDesktop).toBe(true);
      expect(result.current.isWide).toBe(false);
    });

    it('should correctly identify wide screen device', () => {
      window.innerWidth = 2560;
      const { result } = renderHook(() => useResponsive());

      expect(result.current.isMobile).toBe(false);
      expect(result.current.isTablet).toBe(false);
      expect(result.current.isDesktop).toBe(false);
      expect(result.current.isWide).toBe(true);
    });

    it('should have exactly one device type flag true at a time', () => {
      const widths = [500, 800, 1200, 2000];

      widths.forEach((width) => {
        window.innerWidth = width;
        const { result } = renderHook(() => useResponsive());

        const trueFlags = [
          result.current.isMobile,
          result.current.isTablet,
          result.current.isDesktop,
          result.current.isWide,
        ].filter(Boolean);

        expect(trueFlags.length).toBe(1);
      });
    });
  });

  describe('Breakpoint Constants', () => {
    it('should have correct breakpoint values', () => {
      expect(BREAKPOINTS.mobile).toBe(768);
      expect(BREAKPOINTS.tablet).toBe(1024);
      expect(BREAKPOINTS.desktop).toBe(1920);
      expect(BREAKPOINTS.wide).toBe(1920);
    });

    it('should have no gaps between breakpoints', () => {
      // Mobile: < 768
      // Tablet: 768 - 1023
      // Desktop: 1024 - 1919
      // Wide: >= 1920
      
      // Test boundary transitions
      window.innerWidth = 767;
      let { result } = renderHook(() => useResponsive());
      expect(result.current.breakpoint).toBe('mobile');

      window.innerWidth = 768;
      ({ result } = renderHook(() => useResponsive()));
      expect(result.current.breakpoint).toBe('tablet');

      window.innerWidth = 1023;
      ({ result } = renderHook(() => useResponsive()));
      expect(result.current.breakpoint).toBe('tablet');

      window.innerWidth = 1024;
      ({ result } = renderHook(() => useResponsive()));
      expect(result.current.breakpoint).toBe('desktop');

      window.innerWidth = 1919;
      ({ result } = renderHook(() => useResponsive()));
      expect(result.current.breakpoint).toBe('desktop');

      window.innerWidth = 1920;
      ({ result } = renderHook(() => useResponsive()));
      expect(result.current.breakpoint).toBe('wide');
    });
  });

  describe('SSR Compatibility', () => {
    it('should handle SSR environment gracefully', () => {
      // This test verifies the hook doesn't crash in SSR
      // The actual SSR behavior is handled by the getWindowDimensions function
      const { result } = renderHook(() => useResponsive());

      expect(result.current.breakpoint).toBeDefined();
      expect(result.current.dimensions).toBeDefined();
    });
  });
});

describe('useMediaQuery', () => {
  beforeEach(() => {
    // Mock matchMedia
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));
  });

  it('should return false for non-matching query', () => {
    const { result } = renderHook(() => useMediaQuery('(min-width: 1024px)'));
    expect(result.current).toBe(false);
  });

  it('should return true for matching query', () => {
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: true,
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));

    const { result } = renderHook(() => useMediaQuery('(min-width: 1024px)'));
    expect(result.current).toBe(true);
  });

  it('should update when media query changes', () => {
    const listeners: Array<(e: MediaQueryListEvent) => void> = [];
    
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn((event, listener) => {
        if (event === 'change') {
          listeners.push(listener);
        }
      }),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));

    const { result } = renderHook(() => useMediaQuery('(min-width: 1024px)'));
    expect(result.current).toBe(false);

    // Simulate media query change
    act(() => {
      listeners.forEach((listener) => {
        listener({ matches: true } as MediaQueryListEvent);
      });
    });

    expect(result.current).toBe(true);
  });
});

describe('useOrientation', () => {
  beforeEach(() => {
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: query === '(orientation: portrait)',
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));
  });

  it('should detect portrait orientation', () => {
    const { result } = renderHook(() => useOrientation());

    expect(result.current.isPortrait).toBe(true);
    expect(result.current.isLandscape).toBe(false);
    expect(result.current.orientation).toBe('portrait');
  });

  it('should detect landscape orientation', () => {
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: query === '(orientation: landscape)',
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));

    const { result } = renderHook(() => useOrientation());

    expect(result.current.isPortrait).toBe(false);
    expect(result.current.isLandscape).toBe(true);
    expect(result.current.orientation).toBe('landscape');
  });
});

describe('useTouchDevice', () => {
  it('should detect touch device', () => {
    Object.defineProperty(window, 'ontouchstart', {
      writable: true,
      configurable: true,
      value: {},
    });

    const { result } = renderHook(() => useTouchDevice());
    expect(result.current).toBe(true);
  });

  it('should detect non-touch device', () => {
    Object.defineProperty(window, 'ontouchstart', {
      writable: true,
      configurable: true,
      value: undefined,
    });
    Object.defineProperty(navigator, 'maxTouchPoints', {
      writable: true,
      configurable: true,
      value: 0,
    });

    const { result } = renderHook(() => useTouchDevice());
    expect(result.current).toBe(false);
  });
});
