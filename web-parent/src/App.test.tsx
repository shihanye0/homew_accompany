/**
 * 简化版 App - 用于测试基础功能
 * 如果主 App 有问题，可以临时替换使用
 */
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import TestPage from './TestPage';

function AppTest() {
  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#2563EB',
          borderRadius: 8,
        },
      }}
    >
      <TestPage />
    </ConfigProvider>
  );
}

export default AppTest;
