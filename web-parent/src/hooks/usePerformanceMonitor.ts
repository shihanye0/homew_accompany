/**
 * 性能监控 React Hook
 */
import { useEffect, useRef } from 'react';
import { performanceMonitor } from '@/utils/performanceMonitor';

interface UsePerformanceMonitorOptions {
  componentName?: string;
  enabled?: boolean;
  trackRenders?: boolean;
}

export function usePerformanceMonitor(options: UsePerformanceMonitorOptions = {}) {
  const {
    componentName = 'UnnamedComponent',
    enabled = import.meta.env.DEV,
    trackRenders = false,
  } = options;

  const renderCountRef = useRef(0);
  const mountTimeRef = useRef<number>(0);

  useEffect(() => {
    if (!enabled) return;
    mountTimeRef.current = performance.now();
  }, [componentName, enabled, trackRenders]);

  return {
    renderCount: renderCountRef.current,
    startAnimation: (name: string, duration: number) => {
      if (enabled) {
        performanceMonitor.startAnimation(`${componentName}.${name}`, duration);
      }
    },
    endAnimation: (name: string) => {
      if (enabled) {
        performanceMonitor.endAnimation(`${componentName}.${name}`);
      }
    },
  };
}

export function useAnimationPerformance(animationName: string) {
  const enabled = import.meta.env.DEV;

  return {
    startAnimation: (duration: number) => {
      if (enabled) {
        performanceMonitor.startAnimation(animationName, duration);
      }
    },
    endAnimation: () => {
      if (enabled) {
        performanceMonitor.endAnimation(animationName);
      }
    },
  };
}
