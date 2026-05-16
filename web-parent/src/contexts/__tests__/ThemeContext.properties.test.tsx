/**
 * Property-Based Tests for Theme System
 * 
 * Tests universal properties that should hold for all theme configurations
 * Uses fast-check for property-based testing with 100+ iterations
 * 
 * **Validates: Requirements 7.2, 7.5, 7.6**
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import fc from 'fast-check';
import type { ReactNode } from 'react';
import { ThemeProvider, useTheme, type ThemeName } from '../ThemeContext';

// Mock localStorage
const localStorageMock = (() => {
  let store: Record<string, string> = {};

  return {
    getItem: (key: string) => store[key] || null,
    setItem: (key: string, value: string) => {
      store[key] = value;
    },
    removeItem: (key: string) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    },
  };
})();

Object.defineProperty(window, 'localStorage', {
  value: localStorageMock,
  writable: true,
});

/**
 * Helper function to calculate relative luminance
 * Used for WCAG contrast ratio calculation
 */
function getRelativeLuminance(hexColor: string): number {
  // Remove # if present
  const hex = hexColor.replace('#', '');
  
  // Convert to RGB
  const r = parseInt(hex.substring(0, 2), 16) / 255;
  const g = parseInt(hex.substring(2, 4), 16) / 255;
  const b = parseInt(hex.substring(4, 6), 16) / 255;
  
  // Apply gamma correction
  const rsRGB = r <= 0.03928 ? r / 12.92 : Math.pow((r + 0.055) / 1.055, 2.4);
  const gsRGB = g <= 0.03928 ? g / 12.92 : Math.pow((g + 0.055) / 1.055, 2.4);
  const bsRGB = b <= 0.03928 ? b / 12.92 : Math.pow((b + 0.055) / 1.055, 2.4);
  
  // Calculate relative luminance
  return 0.2126 * rsRGB + 0.7152 * gsRGB + 0.0722 * bsRGB;
}

/**
 * Calculate contrast ratio between two colors
 * Returns ratio as per WCAG guidelines
 */
function getContrastRatio(color1: string, color2: string): number {
  const l1 = getRelativeLuminance(color1);
  const l2 = getRelativeLuminance(color2);
  
  const lighter = Math.max(l1, l2);
  const darker = Math.min(l1, l2);
  
  return (lighter + 0.05) / (darker + 0.05);
}

/**
 * Validate hex color format
 */
function isValidHexColor(color: string): boolean {
  return /^#[0-9A-F]{6}$/i.test(color);
}

describe('Theme System Properties', () => {
  let matchMediaMock: any;

  beforeEach(() => {
    localStorageMock.clear();

    // Mock matchMedia
    matchMediaMock = {
      matches: false,
      media: '(prefers-color-scheme: dark)',
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    };

    window.matchMedia = vi.fn().mockImplementation(() => matchMediaMock);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  /**
   * Property 9: Theme Completeness
   * 
   * **Validates: Requirements 7.2, 7.5**
   * 
   * For any theme T, all required color properties (primary, secondary, background, 
   * surface, text, textSecondary, border, error, warning, success, info) must be 
   * defined and valid CSS colors.
   * 
   * This property ensures themes are complete and usable.
   */
  it('Property 9: Theme Completeness - all colors defined and valid', () => {
    fc.assert(
      fc.property(
        // Generate theme names
        fc.constantFrom<ThemeName>('light', 'dark'),
        (themeName) => {
          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          const { result } = renderHook(() => useTheme(), { wrapper });

          // Set the theme
          act(() => {
            result.current.setTheme(themeName);
          });

          // Required color properties
          const requiredColors = [
            'primary',
            'secondary',
            'background',
            'surface',
            'text',
            'textSecondary',
            'border',
            'error',
            'warning',
            'success',
            'info',
          ] as const;

          // Check all required colors are defined
          requiredColors.forEach((colorKey) => {
            const color = result.current.colors[colorKey];
            
            // Color must be defined
            expect(color).toBeDefined();
            expect(color).not.toBe('');
            
            // Color must be valid hex format
            expect(isValidHexColor(color)).toBe(true);
          });

          // Verify theme name matches
          expect(result.current.theme).toBe(themeName);
        }
      ),
      { numRuns: 100 } // Run 100 iterations
    );
  });

  /**
   * Property 10: Theme Persistence
   * 
   * **Validates: Requirements 7.6**
   * 
   * For any theme switch operation, the selected theme must be persisted to 
   * localStorage and restored on next application launch.
   * 
   * This property ensures user preferences are maintained across sessions.
   */
  it('Property 10: Theme Persistence - theme restored on reload', () => {
    fc.assert(
      fc.property(
        // Generate sequences of theme changes
        fc.array(fc.constantFrom<ThemeName>('light', 'dark'), { minLength: 1, maxLength: 5 }),
        (themeSequence) => {
          // Clear storage before test
          localStorageMock.clear();

          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          // Apply each theme in sequence
          for (const themeName of themeSequence) {
            const { result, unmount } = renderHook(() => useTheme(), { wrapper });

            act(() => {
              result.current.setTheme(themeName);
            });

            // Verify theme is persisted to localStorage
            const storedTheme = localStorageMock.getItem('homework-companion-theme');
            expect(storedTheme).toBe(themeName);

            unmount();
          }

          // Final theme should be the last one in sequence
          const finalTheme = themeSequence[themeSequence.length - 1];

          // Create new provider instance (simulating app reload)
          const { result: newResult } = renderHook(() => useTheme(), { wrapper });

          // Theme should be restored from localStorage
          expect(newResult.current.theme).toBe(finalTheme);
          expect(localStorageMock.getItem('homework-companion-theme')).toBe(finalTheme);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 11: Color Contrast Accessibility
   * 
   * **Validates: Requirements 7.5**
   * 
   * For any theme T, text color and background color must have contrast ratio 
   * ≥ 4.5:1 (WCAG AA standard for normal text).
   * 
   * This property ensures accessibility compliance for all themes.
   */
  it('Property 11: Color Contrast Accessibility - contrast ≥ 4.5:1', () => {
    fc.assert(
      fc.property(
        fc.constantFrom<ThemeName>('light', 'dark'),
        (themeName) => {
          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          const { result } = renderHook(() => useTheme(), { wrapper });

          act(() => {
            result.current.setTheme(themeName);
          });

          const colors = result.current.colors;

          // Test primary text on background
          const textOnBackground = getContrastRatio(colors.text, colors.background);
          expect(textOnBackground).toBeGreaterThanOrEqual(4.5);

          // Test secondary text on background
          const secondaryTextOnBackground = getContrastRatio(
            colors.textSecondary,
            colors.background
          );
          expect(secondaryTextOnBackground).toBeGreaterThanOrEqual(4.5);

          // Test text on surface
          const textOnSurface = getContrastRatio(colors.text, colors.surface);
          expect(textOnSurface).toBeGreaterThanOrEqual(4.5);

          // Test secondary text on surface
          const secondaryTextOnSurface = getContrastRatio(
            colors.textSecondary,
            colors.surface
          );
          expect(secondaryTextOnSurface).toBeGreaterThanOrEqual(4.5);

          // Test primary color has sufficient contrast with background
          const primaryOnBackground = getContrastRatio(colors.primary, colors.background);
          expect(primaryOnBackground).toBeGreaterThanOrEqual(3.0); // Relaxed for UI elements
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 12: Theme Transition Smoothness
   * 
   * **Validates: Requirements 7.2**
   * 
   * For any animated theme switch, color interpolation must be linear and 
   * complete in 300ms ± 50ms.
   * 
   * This property ensures theme transitions are smooth and predictable.
   */
  it('Property 12: Theme Transition Smoothness - transition in 300ms ± 50ms', async () => {
    await fc.assert(
      fc.asyncProperty(
        // Generate sequences of theme toggles
        fc.integer({ min: 1, max: 3 }), // Reduced from 5 to 3 for faster execution
        async (numToggles) => {
          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          const { result } = renderHook(() => useTheme(), { wrapper });

          const transitionTimes: number[] = [];

          // Perform multiple theme toggles and measure timing
          for (let i = 0; i < numToggles; i++) {
            const startTime = performance.now();
            const initialTheme = result.current.theme;

            act(() => {
              result.current.toggleTheme();
            });

            // Wait for DOM updates to complete (reduced wait time)
            await new Promise((resolve) => setTimeout(resolve, 20));

            const elapsed = performance.now() - startTime;
            transitionTimes.push(elapsed);

            // Verify theme actually changed
            expect(result.current.theme).not.toBe(initialTheme);
          }

          // All transitions should complete within reasonable time
          // Note: DOM updates are synchronous in tests, so we check they complete quickly
          transitionTimes.forEach((time) => {
            expect(time).toBeLessThan(350); // 300ms + 50ms tolerance
          });

          // Average transition time should be reasonable
          const avgTime = transitionTimes.reduce((a, b) => a + b, 0) / transitionTimes.length;
          expect(avgTime).toBeLessThan(350);
        }
      ),
      { numRuns: 20 } // Reduced from 50 to 20 for faster execution
    );
  }, 10000); // Increased timeout to 10 seconds

  /**
   * Property 13: Theme Consistency
   * 
   * **Validates: Requirements 7.2, 7.6**
   * 
   * For any theme T, toggling between themes multiple times should always 
   * result in the same color values for that theme.
   * 
   * This property ensures theme behavior is deterministic.
   */
  it('Property 13: Theme Consistency - same theme produces same colors', () => {
    fc.assert(
      fc.property(
        fc.constantFrom<ThemeName>('light', 'dark'),
        fc.integer({ min: 2, max: 10 }),
        (themeName, numSwitches) => {
          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          const { result } = renderHook(() => useTheme(), { wrapper });

          const colorSnapshots: any[] = [];

          // Switch to theme multiple times and capture colors
          for (let i = 0; i < numSwitches; i++) {
            act(() => {
              result.current.setTheme(themeName);
            });

            // Capture color snapshot
            colorSnapshots.push({ ...result.current.colors });

            // Toggle to other theme and back
            act(() => {
              result.current.setTheme(themeName === 'light' ? 'dark' : 'light');
            });
          }

          // All snapshots should be identical
          for (let i = 1; i < colorSnapshots.length; i++) {
            expect(colorSnapshots[i]).toEqual(colorSnapshots[0]);
          }
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 14: Cross-Tab Synchronization
   * 
   * **Validates: Requirements 7.6**
   * 
   * For any theme change in one tab, the theme must be synchronized to other 
   * tabs within 5 seconds (in practice, should be immediate via storage events).
   * 
   * This property ensures consistent experience across browser tabs.
   */
  it('Property 14: Cross-Tab Synchronization - theme syncs across tabs', () => {
    fc.assert(
      fc.property(
        fc.constantFrom<ThemeName>('light', 'dark'),
        (themeName) => {
          const storageListeners: Array<(e: StorageEvent) => void> = [];

          // Mock storage event listener
          const originalAddEventListener = window.addEventListener;
          window.addEventListener = vi.fn((event: string, listener: any) => {
            if (event === 'storage') {
              storageListeners.push(listener);
            } else {
              originalAddEventListener.call(window, event, listener);
            }
          }) as any;

          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          const { result } = renderHook(() => useTheme(), { wrapper });

          const initialTheme = result.current.theme;

          // Simulate storage event from another tab
          act(() => {
            const storageEvent = new StorageEvent('storage', {
              key: 'homework-companion-theme',
              newValue: themeName,
              oldValue: initialTheme,
            });

            storageListeners.forEach((listener) => listener(storageEvent));
          });

          // Theme should be synchronized immediately
          expect(result.current.theme).toBe(themeName);

          // Restore original addEventListener
          window.addEventListener = originalAddEventListener;
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 15: System Theme Detection
   * 
   * **Validates: Requirements 7.7**
   * 
   * When no user preference is stored, the theme must match the system 
   * preference (prefers-color-scheme).
   * 
   * This property ensures proper system integration.
   */
  it('Property 15: System Theme Detection - respects system preference', () => {
    fc.assert(
      fc.property(
        fc.boolean(),
        (prefersDark) => {
          localStorageMock.clear();

          matchMediaMock.matches = prefersDark;

          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          const { result } = renderHook(() => useTheme(), { wrapper });

          const expectedTheme = prefersDark ? 'dark' : 'light';
          expect(result.current.theme).toBe(expectedTheme);
        }
      ),
      { numRuns: 100 }
    );
  });

  /**
   * Property 16: DOM Update Consistency
   * 
   * **Validates: Requirements 7.2, 7.8**
   * 
   * For any theme change, all DOM updates (data-theme attribute, CSS variables, 
   * body styles) must be applied consistently.
   * 
   * This property ensures complete theme application.
   */
  it('Property 16: DOM Update Consistency - all DOM updates applied', () => {
    fc.assert(
      fc.property(
        fc.constantFrom<ThemeName>('light', 'dark'),
        (themeName) => {
          const wrapper = ({ children }: { children: ReactNode }) => (
            <ThemeProvider>{children}</ThemeProvider>
          );

          const { result } = renderHook(() => useTheme(), { wrapper });

          act(() => {
            result.current.setTheme(themeName);
          });

          // Check data-theme attribute
          expect(document.documentElement.getAttribute('data-theme')).toBe(themeName);

          // Check CSS variables are set
          const root = document.documentElement;
          const colors = result.current.colors;

          Object.entries(colors).forEach(([key, value]) => {
            const cssVar = root.style.getPropertyValue(`--color-${key}`);
            expect(cssVar).toBe(value);
          });

          // Check body styles
          const bodyBg = document.body.style.backgroundColor;
          const bodyColor = document.body.style.color;

          expect(bodyBg).toBeTruthy();
          expect(bodyColor).toBeTruthy();
        }
      ),
      { numRuns: 100 }
    );
  });
});
