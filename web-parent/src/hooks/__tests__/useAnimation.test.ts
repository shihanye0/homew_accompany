/**
 * Unit tests for useAnimation hook
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { renderHook, act, waitFor } from '@testing-library/react';
import { useAnimation, useAnimationSequence, useAutoAnimation } from '../useAnimation';

describe('useAnimation', () => {
  beforeEach(() => {
    // Reset matchMedia mock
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

  it('should initialize with animation controls', () => {
    const { result } = renderHook(() => useAnimation());

    expect(result.current.controls).toBeDefined();
    expect(result.current.animate).toBeDefined();
    expect(typeof result.current.animate).toBe('function');
  });

  it('should detect reduced motion preference', () => {
    // Mock prefers-reduced-motion
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: query === '(prefers-reduced-motion: reduce)',
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));

    const { result } = renderHook(() => useAnimation());

    expect(result.current.isReducedMotion).toBe(true);
  });

  it('should animate with custom duration', async () => {
    const { result } = renderHook(() => useAnimation({ duration: 0.5 }));

    await act(async () => {
      await result.current.animate({ opacity: 1 });
    });

    // Animation should complete
    expect(result.current.controls).toBeDefined();
  });

  it('should skip animation when reduced motion is enabled', async () => {
    // Mock prefers-reduced-motion
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: query === '(prefers-reduced-motion: reduce)',
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));

    const { result } = renderHook(() => useAnimation());

    const startTime = Date.now();
    await act(async () => {
      await result.current.animate({ opacity: 1 });
    });
    const duration = Date.now() - startTime;

    // Should complete instantly (< 50ms)
    expect(duration).toBeLessThan(50);
  });
});

describe('useAnimationSequence', () => {
  it('should execute animation sequence', async () => {
    const { result } = renderHook(() => useAnimationSequence());

    await act(async () => {
      await result.current.sequence([
        { scale: 1.2, duration: 0.1 },
        { scale: 1, duration: 0.1 },
      ]);
    });

    expect(result.current.controls).toBeDefined();
  });

  it('should skip sequence when reduced motion is enabled', async () => {
    // Mock prefers-reduced-motion
    window.matchMedia = vi.fn().mockImplementation((query) => ({
      matches: query === '(prefers-reduced-motion: reduce)',
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));

    const { result } = renderHook(() => useAnimationSequence());

    const startTime = Date.now();
    await act(async () => {
      await result.current.sequence([
        { scale: 1.2, duration: 0.2 },
        { scale: 1, duration: 0.2 },
      ]);
    });
    const duration = Date.now() - startTime;

    // Should complete instantly
    expect(duration).toBeLessThan(50);
  });
});

describe('useAutoAnimation', () => {
  it('should start animation on mount', async () => {
    const { result } = renderHook(() => 
      useAutoAnimation({ opacity: 1 }, { duration: 0.1 })
    );

    await waitFor(() => {
      expect(result.current.controls).toBeDefined();
    });
  });
});
