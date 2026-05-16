/**
 * usePageTransition Hook
 * 页面过渡动画Hook
 */

import { useLocation } from 'react-router-dom';
import { useState, useEffect } from 'react';

type TransitionDirection = 'forward' | 'backward';

/**
 * 页面过渡Hook
 * @returns 当前过渡方向
 */
export function usePageTransition() {
  const location = useLocation();
  const [direction, setDirection] = useState<TransitionDirection>('forward');
  const [prevPath, setPrevPath] = useState<string>('');

  useEffect(() => {
    // 简单的路径深度比较来判断方向
    const currentDepth = location.pathname.split('/').length;
    const prevDepth = prevPath.split('/').length;

    if (currentDepth > prevDepth) {
      setDirection('forward');
    } else if (currentDepth < prevDepth) {
      setDirection('backward');
    }

    setPrevPath(location.pathname);
  }, [location.pathname]);

  return { direction };
}

/**
 * 获取页面过渡动画变体
 * @param direction 过渡方向
 * @returns 动画变体对象
 */
export function getPageTransitionVariants(direction: TransitionDirection) {
  const xOffset = direction === 'forward' ? 20 : -20;
  const exitXOffset = direction === 'forward' ? -20 : 20;

  return {
    initial: {
      opacity: 0,
      x: xOffset,
    },
    animate: {
      opacity: 1,
      x: 0,
      transition: {
        duration: 0.3,
        ease: [0.4, 0, 0.2, 1],
      },
    },
    exit: {
      opacity: 0,
      x: exitXOffset,
      transition: {
        duration: 0.3,
        ease: [0.4, 0, 0.2, 1],
      },
    },
  };
}
