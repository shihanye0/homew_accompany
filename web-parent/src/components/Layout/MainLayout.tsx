import React, { useState, useEffect } from 'react';
import { Layout, Menu } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  DashboardOutlined,
  MonitorOutlined,
  BarChartOutlined,
  CalendarOutlined,
  SettingOutlined,
  LogoutOutlined,
  MenuOutlined,
} from '@ant-design/icons';
import { useAuthStore } from '../../store/authStore';
import { useChildrenStore } from '../../store/childrenStore';
import { useTheme } from '@/hooks/useTheme';
import { useResponsive } from '@/hooks/useResponsive';
import { ThemeToggle } from '@/components/Common/ThemeToggle';
import { PageTransition } from '@/components/Common/PageTransition';

const { Header, Sider, Content } = Layout;

interface MainLayoutProps {
  children: React.ReactNode;
}

const MainLayout: React.FC<MainLayoutProps> = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuthStore();
  const { children: childrenList, isLoading: childrenLoading, loadChildren } = useChildrenStore();
  const { theme, colors } = useTheme();
  const { isMobile } = useResponsive();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isNavigating, setIsNavigating] = useState(false);

  // 确保孩子列表在所有页面都已加载
  useEffect(() => {
    if (childrenList.length === 0 && !childrenLoading) {
      loadChildren().catch(() => {});
    }
  }, []);

  // 全局 WebSocket 连接管理（所有页面共享，不在单个页面中管理）
  useEffect(() => {
    const { connectWebSocket, disconnectWebSocket } = useChildrenStore.getState();
    const token = localStorage.getItem('access_token');
    if (token) {
      connectWebSocket(token);
    }
    return () => {
      disconnectWebSocket();
    };
  }, []);

  // 菜单项
  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: '首页',
    },
    {
      key: '/monitor',
      icon: <MonitorOutlined />,
      label: '实时监控',
    },
    {
      key: '/analysis',
      icon: <BarChartOutlined />,
      label: '深度分析',
    },
    {
      key: '/calendar',
      icon: <CalendarOutlined />,
      label: '学习日历',
    },
    {
      key: '/settings',
      icon: <SettingOutlined />,
      label: '设置',
    },
  ];

  const handleMenuClick = ({ key }: { key: string }) => {
    setIsNavigating(true);
    setMobileMenuOpen(false);
    
    // Simulate navigation delay for loading state
    setTimeout(() => {
      navigate(key);
      setIsNavigating(false);
    }, 100);
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const toggleMobileMenu = () => {
    setMobileMenuOpen(!mobileMenuOpen);
  };

  return (
    <Layout 
      style={{ 
        minHeight: '100vh',
        backgroundColor: colors.background,
      }}
    >
      {/* 侧边栏 - 桌面端 */}
      {!isMobile && (
        <Sider
          breakpoint="lg"
          collapsedWidth="0"
          style={{
            background: colors.surface,
            boxShadow: '2px 0 8px rgba(0,0,0,0.05)',
          }}
        >
          <div 
            className="p-4 text-center border-b"
            style={{ borderColor: colors.border }}
          >
            <h1 
              className="text-xl font-bold"
              style={{ color: colors.primary }}
            >
              作业陪伴系统
            </h1>
            <p 
              className="text-xs mt-1"
              style={{ color: colors.textSecondary }}
            >
              家长端
            </p>
          </div>
          
          <Menu
            mode="inline"
            selectedKeys={[location.pathname]}
            items={menuItems}
            onClick={handleMenuClick}
            style={{ 
              borderRight: 0,
              background: colors.surface,
            }}
          />
        </Sider>
      )}

      {/* 主内容区 */}
      <Layout>
        {/* 顶部导航 */}
        <Header
          style={{
            background: colors.surface,
            padding: '0 24px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          {/* 移动端汉堡菜单按钮 */}
          {isMobile && (
            <button
              onClick={toggleMobileMenu}
              className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
              aria-label="菜单"
              style={{ minWidth: '44px', minHeight: '44px' }}
            >
              <MenuOutlined style={{ fontSize: '20px', color: colors.text }} />
            </button>
          )}

          <div 
            className="text-lg font-semibold"
            style={{ color: colors.text }}
          >
            {menuItems.find(item => item.key === location.pathname)?.label || '首页'}
          </div>
          
          <div className="flex items-center space-x-4">
            {/* 主题切换按钮 */}
            <ThemeToggle />
            
            <span style={{ color: colors.textSecondary }}>
              👤 {user?.nickname || user?.username || '用户'}
            </span>
            <button
              onClick={handleLogout}
              className="flex items-center space-x-1 transition"
              style={{ 
                color: colors.textSecondary,
                minWidth: '44px',
                minHeight: '44px',
              }}
              onMouseEnter={(e) => e.currentTarget.style.color = colors.error}
              onMouseLeave={(e) => e.currentTarget.style.color = colors.textSecondary}
            >
              <LogoutOutlined />
              <span>退出</span>
            </button>
          </div>
        </Header>

        {/* 移动端侧边菜单抽屉 */}
        {isMobile && (
          <AnimatePresence>
            {mobileMenuOpen && (
              <>
                {/* 遮罩层 */}
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  onClick={toggleMobileMenu}
                  className="fixed inset-0 bg-black bg-opacity-50 z-40"
                  style={{ top: '64px' }}
                />

                {/* 菜单内容 */}
                <motion.div
                  initial={{ x: '-100%' }}
                  animate={{ x: 0 }}
                  exit={{ x: '-100%' }}
                  transition={{ type: 'tween', duration: 0.3 }}
                  className="fixed left-0 bottom-0 w-64 shadow-xl z-50"
                  style={{ 
                    top: '64px',
                    backgroundColor: colors.surface,
                  }}
                >
                  <div className="p-4">
                    {/* 菜单项 */}
                    <nav className="space-y-2">
                      {menuItems.map((item) => {
                        const isActive = location.pathname === item.key;
                        return (
                          <button
                            key={item.key}
                            onClick={() => handleMenuClick({ key: item.key })}
                            className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors"
                            style={{
                              backgroundColor: isActive ? colors.primary : 'transparent',
                              color: isActive ? '#fff' : colors.text,
                              minHeight: '44px',
                            }}
                            onMouseEnter={(e) => {
                              if (!isActive) {
                                e.currentTarget.style.backgroundColor = theme === 'dark' ? '#334155' : '#f3f4f6';
                              }
                            }}
                            onMouseLeave={(e) => {
                              if (!isActive) {
                                e.currentTarget.style.backgroundColor = 'transparent';
                              }
                            }}
                          >
                            {item.icon}
                            <span>{item.label}</span>
                          </button>
                        );
                      })}
                    </nav>
                  </div>
                </motion.div>
              </>
            )}
          </AnimatePresence>
        )}

        {/* 内容区域 - 带页面过渡动画 */}
        <Content
          style={{
            margin: 0,
            minHeight: 280,
            background: colors.background,
            position: 'relative',
          }}
        >
          {/* 导航加载指示器 */}
          {isNavigating && (
            <div 
              className="absolute top-0 left-0 right-0 h-1 z-50"
              style={{ backgroundColor: colors.primary }}
            >
              <motion.div
                className="h-full"
                style={{ backgroundColor: colors.primary, opacity: 0.6 }}
                initial={{ width: '0%' }}
                animate={{ width: '100%' }}
                transition={{ duration: 0.3 }}
              />
            </div>
          )}
          
          {/* 页面内容带过渡动画 */}
          <PageTransition>
            {children}
          </PageTransition>
        </Content>
      </Layout>
    </Layout>
  );
};

export default MainLayout;
