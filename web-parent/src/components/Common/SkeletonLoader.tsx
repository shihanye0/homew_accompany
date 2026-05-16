/**
 * SkeletonLoader Component
 * 骨架屏加载组件
 * 
 * Performance optimizations:
 * - React.memo to prevent unnecessary re-renders
 * - Optimized animation with reduced motion support
 */

import { motion } from 'framer-motion';
import clsx from 'clsx';
import { memo } from 'react';
import { prefersReducedMotion } from '@/config/motion';

interface SkeletonProps {
  className?: string;
  width?: string | number;
  height?: string | number;
  circle?: boolean;
}

/**
 * 基础骨架元素
 * Memoized for performance
 */
export const Skeleton = memo(function Skeleton({ className = '', width, height, circle = false }: SkeletonProps) {
  const pulseAnimation = prefersReducedMotion
    ? {}
    : {
        opacity: [0.5, 1, 0.5],
      };

  return (
    <motion.div
      animate={pulseAnimation}
      transition={{
        duration: 1.5,
        repeat: Infinity,
        ease: 'easeInOut',
      }}
      className={clsx(
        'bg-gray-200 dark:bg-gray-700',
        circle ? 'rounded-full' : 'rounded',
        className
      )}
      style={{
        width: width || '100%',
        height: height || '1rem',
      }}
    />
  );
});

/**
 * 文本行骨架
 * Memoized for performance
 */
interface SkeletonTextProps {
  lines?: number;
  className?: string;
}

export const SkeletonText = memo(function SkeletonText({ lines = 3, className = '' }: SkeletonTextProps) {
  return (
    <div className={clsx('space-y-2', className)}>
      {Array.from({ length: lines }).map((_, i) => (
        <Skeleton
          key={i}
          height="0.875rem"
          width={i === lines - 1 ? '60%' : '100%'}
        />
      ))}
    </div>
  );
});

/**
 * 卡片骨架
 * Memoized for performance
 */
export const SkeletonCard = memo(function SkeletonCard({ className = '' }: { className?: string }) {
  return (
    <div className={clsx('bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm', className)}>
      <div className="flex items-start space-x-4">
        <Skeleton circle width={48} height={48} />
        <div className="flex-1 space-y-3">
          <Skeleton height="1rem" width="40%" />
          <SkeletonText lines={2} />
        </div>
      </div>
    </div>
  );
});

/**
 * 统计卡片骨架
 * Memoized for performance
 */
export const SkeletonStatCard = memo(function SkeletonStatCard({ className = '' }: { className?: string }) {
  return (
    <div className={clsx('bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm', className)}>
      <div className="flex items-start justify-between">
        <div className="flex-1 space-y-2">
          <Skeleton height="0.75rem" width="50%" />
          <Skeleton height="1.5rem" width="70%" />
        </div>
        <Skeleton circle width={40} height={40} />
      </div>
    </div>
  );
});

/**
 * 表格骨架
 * Memoized for performance
 */
interface SkeletonTableProps {
  rows?: number;
  columns?: number;
  className?: string;
}

export const SkeletonTable = memo(function SkeletonTable({ rows = 5, columns = 4, className = '' }: SkeletonTableProps) {
  return (
    <div className={clsx('space-y-3', className)}>
      {/* 表头 */}
      <div className="grid gap-4" style={{ gridTemplateColumns: `repeat(${columns}, 1fr)` }}>
        {Array.from({ length: columns }).map((_, i) => (
          <Skeleton key={`header-${i}`} height="1rem" />
        ))}
      </div>
      
      {/* 表格行 */}
      {Array.from({ length: rows }).map((_, rowIndex) => (
        <div
          key={`row-${rowIndex}`}
          className="grid gap-4"
          style={{ gridTemplateColumns: `repeat(${columns}, 1fr)` }}
        >
          {Array.from({ length: columns }).map((_, colIndex) => (
            <Skeleton key={`cell-${rowIndex}-${colIndex}`} height="0.875rem" />
          ))}
        </div>
      ))}
    </div>
  );
});

/**
 * 图表骨架
 * Memoized for performance
 */
export const SkeletonChart = memo(function SkeletonChart({ className = '' }: { className?: string }) {
  return (
    <div className={clsx('bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm', className)}>
      <Skeleton height="1.25rem" width="40%" className="mb-4" />
      <div className="h-64 flex items-end justify-between space-x-2">
        {Array.from({ length: 7 }).map((_, i) => (
          <Skeleton
            key={i}
            width="100%"
            height={`${Math.random() * 60 + 40}%`}
          />
        ))}
      </div>
    </div>
  );
});

/**
 * 列表骨架
 * Memoized for performance
 */
interface SkeletonListProps {
  items?: number;
  className?: string;
}

export const SkeletonList = memo(function SkeletonList({ items = 5, className = '' }: SkeletonListProps) {
  return (
    <div className={clsx('space-y-3', className)}>
      {Array.from({ length: items }).map((_, i) => (
        <div key={i} className="flex items-center space-x-3">
          <Skeleton circle width={40} height={40} />
          <div className="flex-1 space-y-2">
            <Skeleton height="0.875rem" width="60%" />
            <Skeleton height="0.75rem" width="40%" />
          </div>
        </div>
      ))}
    </div>
  );
});
