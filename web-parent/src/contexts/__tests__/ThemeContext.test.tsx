/**
 * Unit tests for ThemeContext
 * Tests theme toggle, persistence, system theme detection, and cross-tab synchronization
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act, waitFor } from '@testing-library/react';
import { ReactNode } from 'react';
import { ThemeProvider, useTheme, ThemeName } from '../ThemeContext';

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

describe('ThemeContext', () => {
  let matchMediaMock: any;
  let storageListeners: Array<(e: StorageEvent) => void> = [];

  beforeEach(() => {
    // Clear localStorage
    localStorageMock.clear();
    storageListeners = [];

    // Mock matchMedia
    matchMediaMock = {
      matches: false,
      media: '(prefers-color-scheme: dark)',
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn((event: string, listener: any) => {
        if (event === 'change') {
          matchMediaMock.changeListener = listener;
        }
      }),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    };

    window.matchMedia = vi.fn().mockImplementation(() => matchMediaMock);

    // Mock storage event listener
    const originalAddEventListener = window.addEventListener;
    window.addEventListener = vi.fn((event: string, listener: any) => {
      if (event === 'storage') {
        storageListeners.push(listener);
      } else {
        originalAddEventListener.call(window, event, listener);
      }
    }) as any;
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe('Theme Toggle Functionality', () => {
    it('should initialize with light theme by default', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('light');
    });

    it('should toggle from light to dark theme', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.toggleTheme();
      });

      expect(result.current.theme).toBe('dark');
    });

    it('should toggle from dark to light theme', () => {
      localStorageMock.setItem('homework-companion-theme', 'dark');

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('dark');

      act(() => {
        result.current.toggleTheme();
      });

      expect(result.current.theme).toBe('light');
    });

    it('should allow setting theme directly', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.setTheme('dark');
      });

      expect(result.current.theme).toBe('dark');

      act(() => {
        result.current.setTheme('light');
      });

      expect(result.current.theme).toBe('light');
    });

    it('should provide correct colors for light theme', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.colors.primary).toBe('#2563EB');
      expect(result.current.colors.background).toBe('#F8FAFC');
      expect(result.current.colors.text).toBe('#1E293B');
    });

    it('should provide correct colors for dark theme', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.setTheme('dark');
      });

      expect(result.current.colors.primary).toBe('#3B82F6');
      expect(result.current.colors.background).toBe('#0F172A');
      expect(result.current.colors.text).toBe('#F1F5F9');
    });

    it('should update colors when theme changes', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      const lightColors = result.current.colors;

      act(() => {
        result.current.toggleTheme();
      });

      const darkColors = result.current.colors;

      expect(lightColors).not.toEqual(darkColors);
      expect(darkColors.background).toBe('#0F172A');
    });
  });

  describe('Theme Persistence', () => {
    it('should persist theme to localStorage when toggling', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.toggleTheme();
      });

      expect(localStorageMock.getItem('homework-companion-theme')).toBe('dark');
    });

    it('should persist theme to localStorage when setting directly', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.setTheme('dark');
      });

      expect(localStorageMock.getItem('homework-companion-theme')).toBe('dark');
    });

    it('should restore theme from localStorage on initialization', () => {
      localStorageMock.setItem('homework-companion-theme', 'dark');

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('dark');
    });

    it('should ignore invalid theme values in localStorage', () => {
      localStorageMock.setItem('homework-companion-theme', 'invalid');

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      // Should fall back to system theme or light
      expect(['light', 'dark']).toContain(result.current.theme);
    });
  });

  describe('System Theme Detection', () => {
    it('should detect system dark theme preference', () => {
      matchMediaMock.matches = true;

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('dark');
    });

    it('should detect system light theme preference', () => {
      matchMediaMock.matches = false;

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('light');
    });

    it('should prefer stored theme over system theme', () => {
      matchMediaMock.matches = true; // System prefers dark
      localStorageMock.setItem('homework-companion-theme', 'light'); // User chose light

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('light');
    });

    it('should respond to system theme changes when no preference is stored', () => {
      matchMediaMock.matches = false;

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('light');

      // Simulate system theme change
      act(() => {
        if (matchMediaMock.changeListener) {
          matchMediaMock.changeListener({ matches: true } as MediaQueryListEvent);
        }
      });

      expect(result.current.theme).toBe('dark');
    });

    it('should not respond to system theme changes when user has set preference', () => {
      matchMediaMock.matches = false;
      localStorageMock.setItem('homework-companion-theme', 'light');

      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('light');

      // Simulate system theme change
      act(() => {
        if (matchMediaMock.changeListener) {
          matchMediaMock.changeListener({ matches: true } as MediaQueryListEvent);
        }
      });

      // Should remain light because user explicitly set it
      expect(result.current.theme).toBe('light');
    });
  });

  describe('Cross-Tab Synchronization', () => {
    it('should synchronize theme changes across tabs', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      expect(result.current.theme).toBe('light');

      // Simulate storage event from another tab
      act(() => {
        const storageEvent = new StorageEvent('storage', {
          key: 'homework-companion-theme',
          newValue: 'dark',
          oldValue: 'light',
        });

        storageListeners.forEach((listener) => listener(storageEvent));
      });

      expect(result.current.theme).toBe('dark');
    });

    it('should ignore storage events for other keys', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      const initialTheme = result.current.theme;

      // Simulate storage event for different key
      act(() => {
        const storageEvent = new StorageEvent('storage', {
          key: 'other-key',
          newValue: 'dark',
          oldValue: 'light',
        });

        storageListeners.forEach((listener) => listener(storageEvent));
      });

      expect(result.current.theme).toBe(initialTheme);
    });

    it('should ignore invalid theme values from storage events', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      const initialTheme = result.current.theme;

      // Simulate storage event with invalid value
      act(() => {
        const storageEvent = new StorageEvent('storage', {
          key: 'homework-companion-theme',
          newValue: 'invalid',
          oldValue: 'light',
        });

        storageListeners.forEach((listener) => listener(storageEvent));
      });

      expect(result.current.theme).toBe(initialTheme);
    });
  });

  describe('DOM Updates', () => {
    it('should set data-theme attribute on document root', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      renderHook(() => useTheme(), { wrapper });

      expect(document.documentElement.getAttribute('data-theme')).toBe('light');
    });

    it('should update data-theme attribute when theme changes', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.toggleTheme();
      });

      expect(document.documentElement.getAttribute('data-theme')).toBe('dark');
    });

    it('should set CSS variables for theme colors', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      renderHook(() => useTheme(), { wrapper });

      const root = document.documentElement;
      expect(root.style.getPropertyValue('--color-primary')).toBe('#2563EB');
      expect(root.style.getPropertyValue('--color-background')).toBe('#F8FAFC');
    });

    it('should update CSS variables when theme changes', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.setTheme('dark');
      });

      const root = document.documentElement;
      expect(root.style.getPropertyValue('--color-primary')).toBe('#3B82F6');
      expect(root.style.getPropertyValue('--color-background')).toBe('#0F172A');
    });

    it('should set body background and text color', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      renderHook(() => useTheme(), { wrapper });

      expect(document.body.style.backgroundColor).toBe('rgb(248, 250, 252)');
      expect(document.body.style.color).toBe('rgb(30, 41, 59)');
    });
  });

  describe('Error Handling', () => {
    it('should throw error when useTheme is used outside ThemeProvider', () => {
      // Suppress console.error for this test
      const originalError = console.error;
      console.error = vi.fn();

      expect(() => {
        renderHook(() => useTheme());
      }).toThrow('useTheme must be used within a ThemeProvider');

      console.error = originalError;
    });
  });

  describe('Theme Completeness', () => {
    it('should have all required color properties in light theme', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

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
      ];

      requiredColors.forEach((color) => {
        expect(result.current.colors).toHaveProperty(color);
        expect(result.current.colors[color as keyof typeof result.current.colors]).toBeTruthy();
      });
    });

    it('should have all required color properties in dark theme', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      act(() => {
        result.current.setTheme('dark');
      });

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
      ];

      requiredColors.forEach((color) => {
        expect(result.current.colors).toHaveProperty(color);
        expect(result.current.colors[color as keyof typeof result.current.colors]).toBeTruthy();
      });
    });

    it('should have valid hex color format for all colors', () => {
      const wrapper = ({ children }: { children: ReactNode }) => (
        <ThemeProvider>{children}</ThemeProvider>
      );

      const { result } = renderHook(() => useTheme(), { wrapper });

      const hexColorRegex = /^#[0-9A-F]{6}$/i;

      Object.values(result.current.colors).forEach((color) => {
        expect(color).toMatch(hexColorRegex);
      });
    });
  });
});
