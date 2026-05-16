/**
 * 简单测试页面 - 用于验证 React 是否正常工作
 */
import { useState } from 'react';
import { Button } from 'antd';

const TestPage = () => {
  const [count, setCount] = useState(0);

  return (
    <div style={{ padding: '50px', textAlign: 'center' }}>
      <h1 style={{ color: '#2563EB', marginBottom: '20px' }}>
        🎉 React 正常工作！
      </h1>
      
      <div style={{ marginBottom: '20px' }}>
        <p style={{ fontSize: '18px', color: '#666' }}>
          如果你能看到这个页面，说明 React 和 Ant Design 已经正常加载
        </p>
      </div>

      <div style={{ marginBottom: '30px' }}>
        <h2 style={{ color: '#333' }}>计数器测试: {count}</h2>
        <Button 
          type="primary" 
          size="large"
          onClick={() => setCount(count + 1)}
        >
          点击 +1
        </Button>
      </div>

      <div style={{ 
        background: '#f0f0f0', 
        padding: '20px', 
        borderRadius: '8px',
        maxWidth: '600px',
        margin: '0 auto'
      }}>
        <h3>系统信息</h3>
        <ul style={{ textAlign: 'left', lineHeight: '2' }}>
          <li>✅ React 已加载</li>
          <li>✅ Ant Design 已加载</li>
          <li>✅ TypeScript 编译成功</li>
          <li>✅ Vite 开发服务器运行中</li>
        </ul>
      </div>

      <div style={{ marginTop: '30px', color: '#999' }}>
        <p>端口: 3001 | API: http://localhost:8000</p>
      </div>
    </div>
  );
};

export default TestPage;
