/**
 * Unit tests for usePageTransition hook
 */

import { describe, it, expect, vi } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { usePageTransition, useStagger, useScrollAnimation } from '../usePageTransition';

// Wrapper for hooks that need router context
const wrapper = ({ children }: { children: React.ReactNode }) => (
  <BrowserRouter>{children}</BrowserRouter>
);

describe('usePageTransition', () => {
  it('should initialize with forward direction', () => {
    const { result } = renderHook(() => usePageTransition(), { wrapper });

    expect(result.current.direction).toBe('forward');
    expect(result.current.isTransitioning).toBe(false);
    expect(result.current.variants).toBeDefined();
    expect(result.current.transition).toBeDefined();
  });

  it('should provide navigation function', () => {
    const { result } = renderHook(() => usePageTransition(), { wrapper });

    expect(result.current.navigateWithTransition).toBeDefined();
    expect(typeof result.current.navigateWithTransition).toBe('function');
  });

  it('should set transitioning state when navigating', () => {
    const { result } = renderHook(() => usePageTransition(), { wrapper });

    act(() => {
      result.current.navigateWithTransition('/test', 'backward');
    });

    // Should be transitioning immediately after navigation
    expect(result.current.isTransitioning).toBe(true);
  });

  it('should use backward direction when specified', () => {
    const { result } = renderHook(() => usePageTransition(), { wrapper });

    act(() => {
      result.current.navigateWithTransition('/test', 'backward');
    });

    // Direction should be set
    expect(result.current.direction).toBe('backward');
  });
});

describe('useStagger', () => {
  it('should generate stagger configuration', () => {
    const { result } = renderHook(() => useStagger(5, 0.05));

    expect(result.current.containerVariants).toBeDefined();
    expect(result.current.itemVariants).toBeDefined();
    expect(result.current.totalDuration).toBe(5 * 0.05 + 0.3);
  });

  it('should calculate correct total duration', () => {
    const itemCount = 10;
    const delayBetween = 0.1;
    const { result } = renderHook(() => useStagger(itemCount, delayBetween));

    const expectedDuration = itemCount * delayBetween + 0.3;
    expect(result.current.totalDuration).toBe(expectedDuration);
  });

  it('should use default values when not provided', () => {
    const { result } = renderHook(() => useStagger());

    expect(result.current.containerVariants).toBeDefined();
    expect(result.current.itemVariants).toBeDefined();
    expect(result.current.totalDuration).toBe(0.3); // 0 * 0.05 + 0.3
  });
});

describe('useScrollAnimation', () => {
  it('should generate scroll animation configuration', () => {
    const { result } = renderHook(() => useScrollAnimation(0.2));

    expect(result.current.variants).toBeDefined();
    expect(result.current.variants.hidden).toBeDefined();
    expect(result.current.variants.visible).toBeDefined();
    expect(result.current.viewport).toBeDefined();
  });

  it('should use custom threshold', () => {
    const threshold = 0.5;
    const { result } = renderHook(() => useScrollAnimation(threshold));

    expect(result.current.viewport.amount).toBe(threshold);
  });

  it('should animate only once by default', () => {
    const { result } = renderHook(() => useScrollAnimation());

    expect(result.current.viewport.once).toBe(true);
  });
});
