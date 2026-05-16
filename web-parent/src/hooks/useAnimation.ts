/**
 * useAnimation Hook
 * 动画控制Hook - 提供动画控制和配置功能
 */

import { useAnimationControls } from 'framer-motion';
import { useEffect, useState, useRef } from 'react';
import { prefersReducedMotion } from '@/config/motion';

interface AnimationConfig {
  duration?: number;
  easing?: string | number[];
  delay?: number;
}

/**
 * 动画控制Hook
 * @param config 动画配置
 * @returns 动画控制对象和动画函数
 */
export function useAnimation(config: AnimationConfig = {}) {
  const controls = useAnimationControls();

  // 如果用户启用了减少动画偏好,禁用动画
  useEffect(() => {
    if (prefersReducedMotion) {
      // 设置为立即完成状态
      controls.set({ opacity: 1, x: 0, y: 0, scale: 1 });
    }
  }, [controls]);

  /**
   * 执行动画
   * @param variants 动画变体
   * @returns Promise,动画完成时resolve
   */
  const animate = async (variants: any) => {
    if (prefersReducedMotion) {
      // 如果启用了减少动画,立即设置最终状态
      controls.set(variants);
      return Promise.resolve();
    }

    return controls.start({
      ...variants,
      transition: {
        duration: config.duration,
        ease: config.easing,
        delay: config.delay,
        ...variants.transition,
      },
    });
  };

  return { controls, animate };
}

/**
 * 交错动画Hook
 * @param itemCount 项目数量
 * @param staggerDelay 交错延迟(秒)
 * @returns 每个项目的延迟时间数组
 */
export function useStaggerAnimation(itemCount: number, staggerDelay: number = 0.05) {
  const delays = Array.from({ length: itemCount }, (_, i) => i * staggerDelay);
  
  return delays;
}

/**
 * 滚动触发动画Hook
 * @param threshold 触发阈值 (0-1)
 * @returns ref和是否在视口内的状态
 */
export function useScrollAnimation(threshold: number = 0.1) {
  const [isInView, setIsInView] = useState(false);
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    if (!ref.current || prefersReducedMotion) {
      setIsInView(true);
      return;
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsInView(true);
          // 一旦进入视口就停止观察
          observer.disconnect();
        }
      },
      { threshold }
    );

    observer.observe(ref.current);

    return () => observer.disconnect();
  }, [threshold]);

  return { ref, isInView };
}
