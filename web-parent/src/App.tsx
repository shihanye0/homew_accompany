import { useEffect } from 'react';
import { RouterProvider } from 'react-router-dom';
import { ConfigProvider, App as AntdApp } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import { router } from './router';
import { useAuthStore } from './store/authStore';
import { ThemeProvider } from './contexts/ThemeContext';
import { setMessageApi } from './utils/request';

// 在AntdApp内部初始化messageApi，避免静态函数警告
function MessageApiInitializer() {
  const { message } = AntdApp.useApp();
  useEffect(() => {
    setMessageApi(message);
  }, [message]);
  return null;
}

function App() {
  const initAuth = useAuthStore((state) => state.initAuth);

  useEffect(() => {
    // 应用启动时验证token有效性
    initAuth();
  }, [initAuth]);

  return (
    <ThemeProvider>
      <ConfigProvider
        locale={zhCN}
        theme={{
          token: {
            colorPrimary: '#2563EB',
            borderRadius: 8,
          },
        }}
      >
        <AntdApp>
          <MessageApiInitializer />
          <RouterProvider router={router} />
        </AntdApp>
      </ConfigProvider>
    </ThemeProvider>
  );
}

export default App;
