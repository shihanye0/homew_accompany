/**
 * 调试版 App - 显示详细的错误信息
 */
import { useEffect, useState } from 'react';
import { ConfigProvider, Alert, Card, Space, Typography } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import { version as reactVersion } from 'react';

const { Title, Text, Paragraph } = Typography;

function AppDebug() {
  const [errors, setErrors] = useState<string[]>([]);
  const [info, setInfo] = useState<string[]>([]);

  useEffect(() => {
    // 捕获全局错误
    const errorHandler = (event: ErrorEvent) => {
      setErrors(prev => [...prev, `Error: ${event.message} at ${event.filename}:${event.lineno}`]);
    };

    const rejectionHandler = (event: PromiseRejectionEvent) => {
      setErrors(prev => [...prev, `Promise Rejection: ${event.reason}`]);
    };

    window.addEventListener('error', errorHandler);
    window.addEventListener('unhandledrejection', rejectionHandler);

    // 收集系统信息
    setInfo([
      `User Agent: ${navigator.userAgent}`,
      `Location: ${window.location.href}`,
      `React Version: ${reactVersion}`,
      `Timestamp: ${new Date().toLocaleString()}`,
    ]);

    // 测试 localStorage
    try {
      const token = localStorage.getItem('access_token');
      setInfo(prev => [...prev, `Token exists: ${!!token}`]);
    } catch (e) {
      setErrors(prev => [...prev, `localStorage error: ${e}`]);
    }

    return () => {
      window.removeEventListener('error', errorHandler);
      window.removeEventListener('unhandledrejection', rejectionHandler);
    };
  }, []);

  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#2563EB',
        },
      }}
    >
      <div style={{ padding: '40px', maxWidth: '1200px', margin: '0 auto' }}>
        <Title level={2}>🔍 前端调试信息</Title>

        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          {/* 成功信息 */}
          <Card title="✅ 基础功能正常">
            <Alert
              message="React 已成功加载"
              description="如果你能看到这个页面，说明 React、Ant Design 和 TypeScript 都正常工作"
              type="success"
              showIcon
            />
          </Card>

          {/* 系统信息 */}
          <Card title="📊 系统信息">
            {info.map((item, index) => (
              <Paragraph key={index}>
                <Text code>{item}</Text>
              </Paragraph>
            ))}
          </Card>

          {/* 错误信息 */}
          {errors.length > 0 && (
            <Card title="❌ 捕获的错误">
              {errors.map((error, index) => (
                <Alert
                  key={index}
                  message={error}
                  type="error"
                  style={{ marginBottom: '10px' }}
                />
              ))}
            </Card>
          )}

          {errors.length === 0 && (
            <Card title="✨ 无错误">
              <Alert
                message="没有捕获到任何错误"
                description="这是个好消息！问题可能在路由或组件加载中"
                type="info"
                showIcon
              />
            </Card>
          )}

          {/* 下一步建议 */}
          <Card title="🔧 下一步调试">
            <Paragraph>
              <Text strong>1. 检查浏览器控制台（F12）</Text>
              <br />
              查看 Console 标签是否有红色错误信息
            </Paragraph>
            <Paragraph>
              <Text strong>2. 检查 Network 标签</Text>
              <br />
              确认所有 JavaScript 文件都成功加载（状态码 200）
            </Paragraph>
            <Paragraph>
              <Text strong>3. 测试路由</Text>
              <br />
              如果这个页面正常，问题可能在 React Router 配置中
            </Paragraph>
          </Card>
        </Space>
      </div>
    </ConfigProvider>
  );
}

export default AppDebug;
