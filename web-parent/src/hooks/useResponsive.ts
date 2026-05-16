/**
 * useResponsive Hook
 * 响应式设计Hook - 检测屏幕尺寸和断点
 */

import { useState, useEffect } from 'react';
import debounce from 'lodash.debounce';

// 断点定义
export const BREAKPOINTS = {
  mobile: 768,    // < 768px
  tablet: 1024,   // 768px - 1023px
  desktop: 1920,  // 1024px - 1919px
  wide: 1920,     // >= 1920px
} as const;

export type Breakpoint = 'mobile' | 'tablet' | 'desktop' | 'wide';

interface Dimensions {
  width: number;
  height: number;
}

interface ResponsiveState {
  breakpoint: Breakpoint;
  dimensions: Dimensions;
  isMobile: boolean;
  isTablet: boolean;
  isDesktop: boolean;
  isWide: boolean;
}

/**
 * 根据宽度确定当前断点
 */
function getBreakpoint(width: number): Breakpoint {
  if (width < BREAKPOINTS.mobile) {
    return 'mobile';
  } else if (width < BREAKPOINTS.tablet) {
    return 'tablet';
  } else if (width < BREAKPOINTS.wide) {
    return 'desktop';
  } else {
    return 'wide';
  }
}

/**
 * 获取当前窗口尺寸
 */
function getWindowDimensions(): Dimensions {
  if (typeof window === 'undefined') {
    return { width: 1920, height: 1080 }; // SSR默认值
  }
  
  return {
    width: window.innerWidth,
    height: window.innerHeight,
  };
}

/**
 * 响应式设计Hook
 * 监听窗口大小变化并返回当前断点和设备类型
 */
export function useResponsive(): ResponsiveState {
  const [dimensions, setDimensions] = useState<Dimensions>(getWindowDimensions);
  const breakpoint = getBreakpoint(dimensions.width);

  useEffect(() => {
    // 防抖处理resize事件,避免频繁更新
    const handleResize = debounce(() => {
      setDimensions(getWindowDimensions());
    }, 100);

    window.addEventListener('resize', handleResize);

    // 清理函数
    return () => {
      handleResize.cancel();
      window.removeEventListener('resize', handleResize);
    };
  }, []);

  return {
    breakpoint,
    dimensions,
    isMobile: breakpoint === 'mobile',
    isTablet: breakpoint === 'tablet',
    isDesktop: breakpoint === 'desktop',
    isWide: breakpoint === 'wide',
  };
}

/**
 * 媒体查询Hook
 * 监听特定的媒体查询条件
 */
export function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(() => {
    if (typeof window === 'undefined') return false;
    return window.matchMedia(query).matches;
  });

  useEffect(() => {
    if (typeof window === 'undefined') return;

    const mediaQuery = window.matchMedia(query);
    
    const handleChange = (e: MediaQueryListEvent) => {
      setMatches(e.matches);
    };

    // 现代浏览器使用addEventListener
    if (mediaQuery.addEventListener) {
      mediaQuery.addEventListener('change', handleChange);
      return () => mediaQuery.removeEventListener('change', handleChange);
    } else {
      // 旧浏览器兼容
      mediaQuery.addListener(handleChange);
      return () => mediaQuery.removeListener(handleChange);
    }
  }, [query]);

  return matches;
}

/**
 * 方向检测Hook
 * 检测设备方向(横屏/竖屏)
 */
export function useOrientation() {
  const isPortrait = useMediaQuery('(orientation: portrait)');
  const isLandscape = useMediaQuery('(orientation: landscape)');

  return {
    isPortrait,
    isLandscape,
    orientation: isPortrait ? 'portrait' : 'landscape',
  };
}

/**
 * 触摸设备检测Hook
 */
export function useTouchDevice(): boolean {
  const [isTouch, setIsTouch] = useState(false);

  useEffect(() => {
    if (typeof window === 'undefined') return;

    const hasTouch = 
      'ontouchstart' in window ||
      navigator.maxTouchPoints > 0 ||
      // @ts-ignore - 旧版浏览器兼容
      navigator.msMaxTouchPoints > 0;

    setIsTouch(hasTouch);
  }, []);

  return isTouch;
}
