import { createBrowserRouter, Navigate } from 'react-router-dom';
import { useAuthStore } from './store/authStore';
import MainLayout from './components/Layout/MainLayout';
import Login from './pages/Login/index';
import Register from './pages/Register/index';
import Dashboard from './pages/Dashboard/index';
import Monitor from './pages/Monitor/index';
import Analysis from './pages/Analysis/index';
import Calendar from './pages/Calendar/index';
import Settings from './pages/Settings/index';

// 路由守卫组件
const PrivateRoute = ({ children }: { children: React.ReactNode }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  
  // 调试日志
  console.log('PrivateRoute - isAuthenticated:', isAuthenticated);
  
  if (!isAuthenticated) {
    console.log('PrivateRoute - 重定向到登录页');
    return <Navigate to="/login" replace />;
  }
  
  return <MainLayout>{children}</MainLayout>;
};

// 路由配置
export const router = createBrowserRouter([
  {
    path: '/login',
    element: <Login />,
  },
  {
    path: '/register',
    element: <Register />,
  },
  {
    path: '/',
    element: (
      <PrivateRoute>
        <Dashboard />
      </PrivateRoute>
    ),
  },
  {
    path: '/monitor',
    element: (
      <PrivateRoute>
        <Monitor />
      </PrivateRoute>
    ),
  },
  {
    path: '/analysis',
    element: (
      <PrivateRoute>
        <Analysis />
      </PrivateRoute>
    ),
  },
  {
    path: '/calendar',
    element: (
      <PrivateRoute>
        <Calendar />
      </PrivateRoute>
    ),
  },
  {
    path: '/settings',
    element: (
      <PrivateRoute>
        <Settings />
      </PrivateRoute>
    ),
  },
  {
    path: '*',
    element: <Navigate to="/" replace />,
  },
]);
