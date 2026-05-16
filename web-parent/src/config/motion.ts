/**
 * Motion Configuration
 * 动画配置 - 统一管理所有动画参数
 */

// 动画持续时间 (秒)
export const DURATIONS = {
  fast: 0.15,      // 快速交互反馈
  normal: 0.3,     // 标准动画
  slow: 0.4,       // 慢速过渡
  page: 0.3,       // 页面切换
} as const;

// 缓动函数
export const EASINGS = {
  easeInOut: [0.4, 0, 0.2, 1],
  easeOut: [0, 0, 0.2, 1],
  easeIn: [0.4, 0, 1, 1],
  spring: { type: 'spring', stiffness: 300, damping: 30 },
} as const;

// 页面过渡动画变体
export const pageVariants = {
  initial: {
    opacity: 0,
    x: -20,
  },
  animate: {
    opacity: 1,
    x: 0,
    transition: {
      duration: DURATIONS.page,
      ease: EASINGS.easeInOut,
    },
  },
  exit: {
    opacity: 0,
    x: 20,
    transition: {
      duration: DURATIONS.page,
      ease: EASINGS.easeInOut,
    },
  },
};

// 淡入动画变体
export const fadeInVariants = {
  initial: { opacity: 0 },
  animate: { 
    opacity: 1,
    transition: { duration: DURATIONS.normal }
  },
  exit: { 
    opacity: 0,
    transition: { duration: DURATIONS.fast }
  },
};

// 缩放动画变体
export const scaleVariants = {
  initial: { scale: 0.9, opacity: 0 },
  animate: { 
    scale: 1, 
    opacity: 1,
    transition: { duration: DURATIONS.normal, ease: EASINGS.easeOut }
  },
  exit: { 
    scale: 0.9, 
    opacity: 0,
    transition: { duration: DURATIONS.fast }
  },
};

// 交错动画配置
export const staggerConfig = {
  staggerChildren: 0.05,  // 每个子元素延迟50ms
  delayChildren: 0.1,     // 首个子元素延迟100ms
};

// 卡片交错动画变体
export const cardStaggerVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { 
    opacity: 1, 
    y: 0,
    transition: { duration: DURATIONS.normal }
  },
};

// 悬停效果
export const hoverScale = {
  scale: 1.05,
  transition: { duration: DURATIONS.fast },
};

// 点击效果
export const tapScale = {
  scale: 0.95,
  transition: { duration: 0.1 },
};

// 检测用户是否启用了减少动画偏好
export const prefersReducedMotion = 
  typeof window !== 'undefined' && 
  window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// 根据用户偏好调整动画配置
export const getAnimationConfig = (config: any) => {
  if (prefersReducedMotion) {
    return {
      ...config,
      transition: { duration: 0 },
    };
  }
  return config;
};
