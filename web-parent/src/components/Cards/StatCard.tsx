import { Card, Statistic } from 'antd';
import { ArrowUpOutlined, ArrowDownOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import { cardStaggerVariants } from '@/config/motion';
import React, { memo } from 'react';

interface StatCardProps {
  title: string;
  value: number | string;
  suffix?: string;
  prefix?: string;
  trend?: {
    value: number;
    isPositive: boolean;
  };
  valueStyle?: React.CSSProperties;
  styles?: {
    content?: React.CSSProperties;
  };
  loading?: boolean;
  delay?: number;
}

// 【性能优化】使用 React.memo 防止不必要的重渲染
const StatCard: React.FC<StatCardProps> = memo(({
  title,
  value,
  suffix,
  prefix,
  trend,
  valueStyle,
  styles,
  loading = false,
  delay = 0,
}) => {
  const statisticStyles = styles || (valueStyle ? { content: valueStyle } : undefined);

  return (
    <motion.div
      variants={cardStaggerVariants}
      initial="initial"
      animate="animate"
      transition={{ delay }}
      whileHover={{ scale: 1.05, transition: { duration: 0.15 } }}
      whileTap={{ scale: 0.98 }}
    >
      <Card loading={loading} className="hover:shadow-lg transition-shadow duration-200 dark:bg-surface dark:border-border">
        <Statistic
          title={title}
          value={value}
          suffix={suffix}
          prefix={prefix}
          styles={statisticStyles}
        />
        {trend && (
          <div className={`text-sm mt-2 ${trend.isPositive ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'}`}>
            {trend.isPositive ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
            <span className="ml-1">
              {trend.isPositive ? '+' : ''}{trend.value}
            </span>
          </div>
        )}
      </Card>
    </motion.div>
  );
});

export default StatCard;
