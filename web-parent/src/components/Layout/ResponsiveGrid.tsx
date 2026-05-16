/**
 * ResponsiveGrid Component
 * 响应式网格布局组件
 */

import type { ReactNode } from 'react';
import { useResponsive } from '@/hooks/useResponsive';
import clsx from 'clsx';

interface ResponsiveGridProps {
  children: ReactNode;
  className?: string;
  gap?: 'sm' | 'md' | 'lg';
}

/**
 * 响应式网格容器
 * 根据屏幕尺寸自动调整列数
 * - Mobile: 1列
 * - Tablet: 2列
 * - Desktop: 3列
 * - Wide: 4列
 */
export function ResponsiveGrid({ children, className = '', gap = 'md' }: ResponsiveGridProps) {
  const { isMobile, isTablet, isDesktop, isWide } = useResponsive();

  const gapClasses = {
    sm: 'gap-2',
    md: 'gap-4',
    lg: 'gap-6',
  };

  const gridClasses = clsx(
    'grid',
    gapClasses[gap],
    {
      'grid-cols-1': isMobile,
      'grid-cols-2': isTablet,
      'grid-cols-3': isDesktop,
      'grid-cols-4': isWide,
    },
    className
  );

  return <div className={gridClasses}>{children}</div>;
}

/**
 * 自定义列数的响应式网格
 */
interface CustomGridProps extends ResponsiveGridProps {
  cols?: {
    mobile?: number;
    tablet?: number;
    desktop?: number;
    wide?: number;
  };
}

export function CustomGrid({ 
  children, 
  className = '', 
  gap = 'md',
  cols = { mobile: 1, tablet: 2, desktop: 3, wide: 4 }
}: CustomGridProps) {
  const { breakpoint } = useResponsive();

  const gapClasses = {
    sm: 'gap-2',
    md: 'gap-4',
    lg: 'gap-6',
  };

  const colsMap = {
    mobile: cols.mobile || 1,
    tablet: cols.tablet || 2,
    desktop: cols.desktop || 3,
    wide: cols.wide || 4,
  };

  const currentCols = colsMap[breakpoint];

  return (
    <div 
      className={clsx('grid', gapClasses[gap], className)}
      style={{ gridTemplateColumns: `repeat(${currentCols}, minmax(0, 1fr))` }}
    >
      {children}
    </div>
  );
}

/**
 * 响应式容器
 * 限制最大宽度并居中
 */
interface ResponsiveContainerProps {
  children: ReactNode;
  className?: string;
  padding?: boolean;
}

export function ResponsiveContainer({ 
  children, 
  className = '',
  padding = true 
}: ResponsiveContainerProps) {
  const { isMobile, isTablet } = useResponsive();

  return (
    <div 
      className={clsx(
        'mx-auto w-full',
        {
          'max-w-mobile px-4': isMobile && padding,
          'max-w-tablet px-6': isTablet && padding,
          'max-w-desktop px-8': !isMobile && !isTablet && padding,
          'max-w-mobile': isMobile && !padding,
          'max-w-tablet': isTablet && !padding,
          'max-w-desktop': !isMobile && !isTablet && !padding,
        },
        className
      )}
    >
      {children}
    </div>
  );
}
