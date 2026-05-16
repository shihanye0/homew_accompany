/**
 * HoverCard Component
 * 带增强悬停效果的卡片包装器
 */

import React from 'react';
import { motion } from 'framer-motion';
import { hoverScale, tapScale } from '@/config/motion';

interface HoverCardProps {
  children: React.ReactNode;
  className?: string;
  onClick?: () => void;
  disabled?: boolean;
}

const HoverCard: React.FC<HoverCardProps> = ({ 
  children, 
  className = '', 
  onClick,
  disabled = false 
}) => {
  return (
    <motion.div
      className={className}
      whileHover={disabled ? {} : hoverScale}
      whileTap={disabled ? {} : tapScale}
      onClick={disabled ? undefined : onClick}
      style={{ cursor: disabled ? 'default' : onClick ? 'pointer' : 'default' }}
    >
      {children}
    </motion.div>
  );
};

export default HoverCard;
