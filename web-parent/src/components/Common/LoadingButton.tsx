import { memo } from 'react';
import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { motion } from 'framer-motion';
import clsx from 'clsx';

interface LoadingButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  loading?: boolean;
  children: ReactNode;
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  fullWidth?: boolean;
}

const VARIANT_CLASSES = {
  primary: 'bg-primary text-white hover:bg-blue-700 disabled:bg-gray-300',
  secondary: 'bg-gray-200 text-gray-900 hover:bg-gray-300 disabled:bg-gray-100',
  danger: 'bg-red-600 text-white hover:bg-red-700 disabled:bg-gray-300',
  ghost: 'bg-transparent text-gray-700 hover:bg-gray-100 disabled:bg-transparent',
} as const;

const SIZE_CLASSES = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-base',
  lg: 'px-6 py-3 text-lg',
} as const;

export const LoadingButton = memo(function LoadingButton({
  loading = false,
  children,
  variant = 'primary',
  size = 'md',
  fullWidth = false,
  className = '',
  disabled,
  ...props
}: LoadingButtonProps) {
  return (
    <motion.button
      whileHover={!loading && !disabled ? { scale: 1.02 } : undefined}
      whileTap={!loading && !disabled ? { scale: 0.98 } : undefined}
      className={clsx(
        'relative rounded-lg font-medium transition-colors',
        'focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2',
        'disabled:cursor-not-allowed disabled:opacity-60',
        VARIANT_CLASSES[variant],
        SIZE_CLASSES[size],
        fullWidth && 'w-full',
        className
      )}
      disabled={loading || disabled}
      onDrag={undefined}
      onDragStart={undefined}
      onDragEnd={undefined}
      {...(props as any)}
    >
      {loading && (
        <span className="absolute inset-0 flex items-center justify-center">
          <svg
            className="animate-spin h-5 w-5"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
        </span>
      )}

      <span className={clsx('flex items-center justify-center gap-2', loading && 'invisible')}>
        {children}
      </span>
    </motion.button>
  );
});

const ICON_SIZE_CLASSES = {
  sm: 'p-1.5',
  md: 'p-2',
  lg: 'p-3',
} as const;

interface IconButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  icon: ReactNode;
  loading?: boolean;
  size?: 'sm' | 'md' | 'lg';
}

export const IconButton = memo(function IconButton({
  icon,
  loading = false,
  size = 'md',
  className = '',
  disabled,
  ...props
}: IconButtonProps) {
  return (
    <motion.button
      whileHover={!loading && !disabled ? { scale: 1.1 } : undefined}
      whileTap={!loading && !disabled ? { scale: 0.9 } : undefined}
      className={clsx(
        'relative rounded-lg transition-colors',
        'hover:bg-gray-100 dark:hover:bg-gray-800',
        'focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2',
        'disabled:cursor-not-allowed disabled:opacity-60',
        ICON_SIZE_CLASSES[size],
        className
      )}
      disabled={loading || disabled}
      onDrag={undefined}
      onDragStart={undefined}
      onDragEnd={undefined}
      {...(props as any)}
    >
      {loading ? (
        <svg
          className="animate-spin h-5 w-5"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="4"
          />
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          />
        </svg>
      ) : (
        icon
      )}
    </motion.button>
  );
});
