/**
 * ResponsiveCard Component
 * 响应式卡片组件
 */

import type { ReactNode } from 'react';
import { motion } from 'framer-motion';
import { useResponsive } from '@/hooks/useResponsive';
import clsx from 'clsx';
import { cardStaggerVariants } from '@/config/motion';

interface ResponsiveCardProps {
  children: ReactNode;
  className?: string;
  hoverable?: boolean;
  onClick?: () => void;
}

/**
 * 响应式卡片
 * 根据屏幕尺寸调整内边距和圆角
 */
export function ResponsiveCard({ 
  children, 
  className = '',
  hoverable = false,
  onClick
}: ResponsiveCardProps) {
  const { isMobile } = useResponsive();

  const cardClasses = clsx(
    'bg-white rounded-lg shadow-sm border border-gray-200',
    {
      'p-3': isMobile,
      'p-4': !isMobile,
      'cursor-pointer transition-shadow hover:shadow-md': hoverable,
    },
    className
  );

  return (
    <motion.div
      variants={cardStaggerVariants}
      className={cardClasses}
      onClick={onClick}
      whileHover={hoverable ? { y: -2 } : undefined}
    >
      {children}
    </motion.div>
  );
}

/**
 * 统计卡片
 * 用于显示统计数据
 */
interface StatCardProps {
  title: string;
  value: string | number;
  icon?: ReactNode;
  trend?: {
    value: number;
    isPositive: boolean;
  };
  className?: string;
}

export function StatCard({ title, value, icon, trend, className = '' }: StatCardProps) {
  const { isMobile } = useResponsive();

  return (
    <ResponsiveCard className={className}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className={clsx(
            'text-gray-600 mb-1',
            isMobile ? 'text-xs' : 'text-sm'
          )}>
            {title}
          </p>
          <p className={clsx(
            'font-semibold text-gray-900',
            isMobile ? 'text-xl' : 'text-2xl'
          )}>
            {value}
          </p>
          {trend && (
            <p className={clsx(
              'text-xs mt-1',
              trend.isPositive ? 'text-green-600' : 'text-red-600'
            )}>
              {trend.isPositive ? '↑' : '↓'} {Math.abs(trend.value)}%
            </p>
          )}
        </div>
        {icon && (
          <div className={clsx(
            'text-primary',
            isMobile ? 'text-2xl' : 'text-3xl'
          )}>
            {icon}
          </div>
        )}
      </div>
    </ResponsiveCard>
  );
}

/**
 * 信息卡片
 * 带标题和内容的卡片
 */
interface InfoCardProps {
  title: string;
  children: ReactNode;
  actions?: ReactNode;
  className?: string;
}

export function InfoCard({ title, children, actions, className = '' }: InfoCardProps) {
  const { isMobile } = useResponsive();

  return (
    <ResponsiveCard className={className}>
      <div className="flex items-center justify-between mb-3">
        <h3 className={clsx(
          'font-semibold text-gray-900',
          isMobile ? 'text-base' : 'text-lg'
        )}>
          {title}
        </h3>
        {actions && <div>{actions}</div>}
      </div>
      <div className={clsx(
        'text-gray-600',
        isMobile ? 'text-sm' : 'text-base'
      )}>
        {children}
      </div>
    </ResponsiveCard>
  );
}
