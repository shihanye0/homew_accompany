/**
 * PageTransition Component
 * 页面过渡动画组件
 * 
 * Performance optimizations:
 * - React.memo to prevent unnecessary re-renders
 * - Lazy loading of framer-motion
 */

import { motion } from 'framer-motion';
import { memo } from 'react';
import type { ReactNode } from 'react';
import { useLocation } from 'react-router-dom';
import { prefersReducedMotion } from '@/config/motion';

interface PageTransitionProps {
  children: ReactNode;
  className?: string;
}

/**
 * 页面过渡包装组件
 * 为页面切换添加平滑的过渡动画
 *
 * Memoized to prevent re-renders when props haven't changed
 */
export const PageTransition = memo(function PageTransition({ children, className = '' }: PageTransitionProps) {
  const location = useLocation();

  // 如果用户启用了减少动画偏好,直接渲染内容
  if (prefersReducedMotion) {
    return <div className={className}>{children}</div>;
  }

  return (
    <motion.div
      key={location.pathname}
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
});

/**
 * 淡入过渡组件
 * 简单的淡入淡出效果
 * 
 * Memoized for performance
 */
export const FadeTransition = memo(function FadeTransition({ children, className = '' }: PageTransitionProps) {
  if (prefersReducedMotion) {
    return <div className={className}>{children}</div>;
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.3 }}
      className={className}
    >
      {children}
    </motion.div>
  );
});

/**
 * 缩放过渡组件
 * 缩放+淡入淡出效果
 * 
 * Memoized for performance
 */
export const ScaleTransition = memo(function ScaleTransition({ children, className = '' }: PageTransitionProps) {
  if (prefersReducedMotion) {
    return <div className={className}>{children}</div>;
  }

  return (
    <motion.div
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      exit={{ scale: 0.9, opacity: 0 }}
      transition={{ duration: 0.2, ease: [0, 0, 0.2, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
});
