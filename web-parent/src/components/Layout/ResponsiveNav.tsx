/**
 * ResponsiveNav Component
 * 响应式导航组件 - 移动端显示汉堡菜单
 */

import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useResponsive } from '@/hooks/useResponsive';
import clsx from 'clsx';

interface NavItem {
  path: string;
  label: string;
  icon?: string;
}

interface ResponsiveNavProps {
  items: NavItem[];
  logo?: React.ReactNode;
  actions?: React.ReactNode;
}

/**
 * 响应式导航栏
 * 桌面端: 水平导航
 * 移动端: 汉堡菜单
 */
export function ResponsiveNav({ items, logo, actions }: ResponsiveNavProps) {
  const { isMobile } = useResponsive();
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const location = useLocation();

  const toggleMenu = () => setIsMenuOpen(!isMenuOpen);
  const closeMenu = () => setIsMenuOpen(false);

  if (isMobile) {
    return (
      <>
        {/* 移动端导航栏 */}
        <nav className="bg-white border-b border-gray-200 px-4 py-3">
          <div className="flex items-center justify-between">
            {/* Logo */}
            <div className="flex items-center">
              {logo}
            </div>

            {/* 汉堡菜单按钮 */}
            <button
              onClick={toggleMenu}
              className="p-2 rounded-lg hover:bg-gray-100 transition-colors min-w-touch min-h-touch"
              aria-label="菜单"
            >
              <svg
                className="w-6 h-6 text-gray-600"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                {isMenuOpen ? (
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M6 18L18 6M6 6l12 12"
                  />
                ) : (
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M4 6h16M4 12h16M4 18h16"
                  />
                )}
              </svg>
            </button>
          </div>
        </nav>

        {/* 移动端菜单抽屉 */}
        <AnimatePresence>
          {isMenuOpen && (
            <>
              {/* 遮罩层 */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={closeMenu}
                className="fixed inset-0 bg-black bg-opacity-50 z-40"
              />

              {/* 菜单内容 */}
              <motion.div
                initial={{ x: '100%' }}
                animate={{ x: 0 }}
                exit={{ x: '100%' }}
                transition={{ type: 'tween', duration: 0.3 }}
                className="fixed top-0 right-0 bottom-0 w-64 bg-white shadow-xl z-50"
              >
                <div className="p-4">
                  {/* 关闭按钮 */}
                  <button
                    onClick={closeMenu}
                    className="mb-4 p-2 rounded-lg hover:bg-gray-100 min-w-touch min-h-touch"
                    aria-label="关闭菜单"
                  >
                    <svg
                      className="w-6 h-6 text-gray-600"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M6 18L18 6M6 6l12 12"
                      />
                    </svg>
                  </button>

                  {/* 菜单项 */}
                  <nav className="space-y-2">
                    {items.map((item) => {
                      const isActive = location.pathname === item.path;
                      return (
                        <Link
                          key={item.path}
                          to={item.path}
                          onClick={closeMenu}
                          className={clsx(
                            'block px-4 py-3 rounded-lg transition-colors min-h-touch',
                            isActive
                              ? 'bg-primary text-white'
                              : 'text-gray-700 hover:bg-gray-100'
                          )}
                        >
                          {item.label}
                        </Link>
                      );
                    })}
                  </nav>

                  {/* 操作按钮 */}
                  {actions && (
                    <div className="mt-6 pt-6 border-t border-gray-200">
                      {actions}
                    </div>
                  )}
                </div>
              </motion.div>
            </>
          )}
        </AnimatePresence>
      </>
    );
  }

  // 桌面端导航栏
  return (
    <nav className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="max-w-desktop mx-auto flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center">
          {logo}
        </div>

        {/* 导航项 */}
        <div className="flex items-center space-x-1">
          {items.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={clsx(
                  'px-4 py-2 rounded-lg transition-colors',
                  isActive
                    ? 'bg-primary text-white'
                    : 'text-gray-700 hover:bg-gray-100'
                )}
              >
                {item.label}
              </Link>
            );
          })}
        </div>

        {/* 操作按钮 */}
        {actions && <div className="flex items-center space-x-2">{actions}</div>}
      </div>
    </nav>
  );
}
