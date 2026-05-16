/**
 * ThemeToggle Component
 * 主题切换按钮组件
 */

import { motion } from 'framer-motion';
import { useTheme } from '@/hooks/useTheme';
import { prefersReducedMotion } from '@/config/motion';

interface ThemeToggleProps {
  className?: string;
  showLabel?: boolean;
}

/**
 * 主题切换按钮
 * 显示太阳/月亮图标,点击切换主题
 */
export function ThemeToggle({ className = '', showLabel = false }: ThemeToggleProps) {
  const { theme, toggleTheme } = useTheme();

  const isDark = theme === 'dark';

  return (
    <button
      onClick={toggleTheme}
      className={`
        flex items-center gap-2 px-3 py-2 rounded-lg
        transition-colors duration-200
        hover:bg-gray-100 dark:hover:bg-gray-800
        ${className}
      `}
      aria-label={isDark ? '切换到浅色主题' : '切换到深色主题'}
      title={isDark ? '切换到浅色主题' : '切换到深色主题'}
    >
      {/* 图标容器 */}
      <motion.div
        className="relative w-5 h-5"
        animate={prefersReducedMotion ? {} : { rotate: isDark ? 180 : 0 }}
        transition={{ duration: 0.3 }}
      >
        {/* 太阳图标 (浅色模式) */}
        <motion.svg
          className="absolute inset-0 text-yellow-500"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          initial={false}
          animate={prefersReducedMotion ? {} : {
            opacity: isDark ? 0 : 1,
            scale: isDark ? 0.5 : 1,
          }}
          transition={{ duration: 0.2 }}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"
          />
        </motion.svg>

        {/* 月亮图标 (深色模式) */}
        <motion.svg
          className="absolute inset-0 text-blue-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          initial={false}
          animate={prefersReducedMotion ? {} : {
            opacity: isDark ? 1 : 0,
            scale: isDark ? 1 : 0.5,
          }}
          transition={{ duration: 0.2 }}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"
          />
        </motion.svg>
      </motion.div>

      {/* 可选的文字标签 */}
      {showLabel && (
        <span className="text-sm text-gray-700 dark:text-gray-300">
          {isDark ? '深色' : '浅色'}
        </span>
      )}
    </button>
  );
}

/**
 * 简单的主题切换开关
 * 使用开关样式而非图标
 */
export function ThemeSwitch({ className = '' }: { className?: string }) {
  const { theme, toggleTheme } = useTheme();
  const isDark = theme === 'dark';

  return (
    <button
      onClick={toggleTheme}
      className={`
        relative inline-flex h-6 w-11 items-center rounded-full
        transition-colors duration-200
        ${isDark ? 'bg-blue-600' : 'bg-gray-300'}
        ${className}
      `}
      role="switch"
      aria-checked={isDark}
      aria-label="切换主题"
    >
      <motion.span
        className="inline-block h-4 w-4 rounded-full bg-white shadow-sm"
        animate={prefersReducedMotion ? {} : {
          x: isDark ? 24 : 4,
        }}
        transition={{ type: 'spring', stiffness: 500, damping: 30 }}
      />
    </button>
  );
}
