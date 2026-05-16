/**
 * Property-Based Tests for Animation System
 * 
 * Tests universal properties that should hold for all animation configurations
 * Uses fast-check for property-based testing with 100+ iterations
 */

import { describe, it, expect } from 'vitest';
import { renderHook, act, waitFor } from '@testing-library/react';
import fc from 'fast-check';
import { useAnimation } from '../useAnimation';

describe('Animation Properties', () => {
  /**
   * Property 1: Animation Smoothness
   * 
   * **Validates: Requirements 5.1, 5.6**
   * 
   * For any animation with duration D milliseconds, the animation must complete 
   * within D ± 50ms and maintain smooth execution.
   * 
   * This property ensures animations are predictable and complete within expected timeframes.
   */
  it('Property 1: Animation Smoothness - animations complete within duration ± 50ms', async () => {
    await fc.assert(
      fc.asyncProperty(
        // Generate random durations between 100ms and 1000ms
        fc.integer({ min: 100, max: 1000 }),
        async (duration) => {
          const { result } = renderHook(() => useAnimation({ duration: duration / 1000 }));

          const startTime = performance.now();

          await act(async () => {
            await result.current.animate({ opacity: 1, scale: 1 });
          });

          const elapsed = performance.now() - startTime;

          // Animation must complete within duration ± 50ms tolerance
          const tolerance = 50;
          const withinTolerance = Math.abs(elapsed - duration) <= tolerance;

          expect(withinTolerance).toBe(true);
        }
      ),
      { numRuns: 100 } // Run 100 iterations with different durations
    );
  });

  /**
   * Property 2: Animation Non-Blocking
   * 
   * **Validates: Requirements 5.6, 5.7**
   * 
   * For any UI animation, the main thread must remain responsive and user 
   * interactions must be processed within 100ms.
   * 
   * This property ensures animations don't block the UI or degrade user experience.
   */
  it('Property 2: Animation Non-Blocking - UI remains responsive during animations', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.record({
          duration: fc.integer({ min: 200, max: 800 }),
          opacity: fc.double({ min: 0, max: 1 }),
          scale: fc.double({ min: 0.5, max: 1.5 }),
        }),
        async (config) => {
          const { result } = renderHook(() => 
            useAnimation({ duration: config.duration / 1000 })
          );

          let interactionProcessed = false;
          const interactionStartTime = performance.now();

          // Start animation
          const animationPromise = act(async () => {
            await result.current.animate({
              opacity: config.opacity,
              scale: config.scale,
            });
          });

          // Simulate user interaction during animation
          setTimeout(() => {
            interactionProcessed = true;
          }, 10);

          // Wait for animation to complete
          await animationPromise;

          const interactionTime = performance.now() - interactionStartTime;

          // Interaction should be processed quickly (< 100ms)
          expect(interactionProcessed).toBe(true);
          expect(interactionTime).toBeLessThan(100);
        }
      ),
      { numRuns: 50 } // Run 50 iterations
    );
  });

  /**
   * Property 3: Animation Frame Budget
   * 
   * **Validates: Requirements 5.6, 10.2**
   * 
   * For any animation frame, the computation time must be ≤ 16ms to maintain 60fps.
   * 
   * This property ensures smooth animations without frame drops.
   */
  it('Property 3: Frame Budget - animation frames complete within 16ms budget', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.record({
          duration: fc.integer({ min: 300, max: 600 }),
          properties: fc.record({
            x: fc.integer({ min: -100, max: 100 }),
            y: fc.integer({ min: -100, max: 100 }),
            opacity: fc.double({ min: 0, max: 1 }),
          }),
        }),
        async (config) => {
          const { result } = renderHook(() => 
            useAnimation({ duration: config.duration / 1000 })
          );

          const frameTimes: number[] = [];
          let lastFrameTime = performance.now();

          // Mock requestAnimationFrame to measure frame times
          const originalRAF = window.requestAnimationFrame;
          window.requestAnimationFrame = (callback) => {
            return originalRAF(() => {
              const currentTime = performance.now();
              const frameTime = currentTime - lastFrameTime;
              if (frameTime > 0) {
                frameTimes.push(frameTime);
              }
              lastFrameTime = currentTime;
              callback(currentTime);
            });
          };

          await act(async () => {
            await result.current.animate(config.properties);
          });

          // Restore original RAF
          window.requestAnimationFrame = originalRAF;

          // At least 90% of frames should be within 16ms budget
          if (frameTimes.length > 0) {
            const framesWithinBudget = frameTimes.filter(t => t <= 16).length;
            const percentage = (framesWithinBudget / frameTimes.length) * 100;
            
            expect(percentage).toBeGreaterThanOrEqual(90);
          }
        }
      ),
      { numRuns: 30 } // Run 30 iterations (fewer due to complexity)
    );
  });

  /**
   * Property 4: Reduced Motion Respect
   * 
   * **Validates: Requirements 5.7, 11.7**
   * 
   * When prefers-reduced-motion is enabled, animations must complete instantly 
   * (< 50ms) regardless of configured duration.
   * 
   * This property ensures accessibility for users with motion sensitivity.
   */
  it('Property 4: Reduced Motion - animations complete instantly when reduced motion is preferred', async () => {
    // Mock prefers-reduced-motion
    const originalMatchMedia = window.matchMedia;
    window.matchMedia = (query: string) => ({
      matches: query === '(prefers-reduced-motion: reduce)',
      media: query,
      onchange: null,
      addListener: () => {},
      removeListener: () => {},
      addEventListener: () => {},
      removeEventListener: () => {},
      dispatchEvent: () => true,
    });

    await fc.assert(
      fc.asyncProperty(
        fc.integer({ min: 200, max: 1000 }),
        async (duration) => {
          const { result } = renderHook(() => useAnimation({ duration: duration / 1000 }));

          const startTime = performance.now();

          await act(async () => {
            await result.current.animate({ opacity: 1 });
          });

          const elapsed = performance.now() - startTime;

          // Should complete instantly (< 50ms) regardless of configured duration
          expect(elapsed).toBeLessThan(50);
        }
      ),
      { numRuns: 100 }
    );

    // Restore original matchMedia
    window.matchMedia = originalMatchMedia;
  });

  /**
   * Property 5: Animation Consistency
   * 
   * **Validates: Requirements 5.1, 5.6**
   * 
   * For any animation configuration, calling animate() multiple times with the 
   * same parameters should produce consistent results.
   * 
   * This property ensures animation behavior is deterministic and predictable.
   */
  it('Property 5: Animation Consistency - same config produces consistent results', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.record({
          duration: fc.integer({ min: 100, max: 500 }),
          opacity: fc.double({ min: 0, max: 1 }),
        }),
        async (config) => {
          const { result } = renderHook(() => 
            useAnimation({ duration: config.duration / 1000 })
          );

          const durations: number[] = [];

          // Run animation 3 times with same config
          for (let i = 0; i < 3; i++) {
            const startTime = performance.now();

            await act(async () => {
              await result.current.animate({ opacity: config.opacity });
            });

            durations.push(performance.now() - startTime);
          }

          // All durations should be similar (within 100ms of each other)
          const maxDuration = Math.max(...durations);
          const minDuration = Math.min(...durations);
          const variance = maxDuration - minDuration;

          expect(variance).toBeLessThan(100);
        }
      ),
      { numRuns: 50 }
    );
  });
});
