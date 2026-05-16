import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';
import 'antd/dist/reset.css';
import App from './App.tsx';  // 恢复原版本

console.log('🚀 main.tsx 开始执行');
console.log('📍 Root element:', document.getElementById('root'));

try {
  const rootElement = document.getElementById('root');
  if (!rootElement) {
    throw new Error('Root element not found!');
  }

  console.log('✅ Root element found, creating React root...');
  const root = createRoot(rootElement);
  
  console.log('✅ React root created, rendering app...');
  root.render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
  
  console.log('✅ App rendered successfully!');
} catch (error) {
  console.error('❌ Fatal error:', error);
  document.body.innerHTML = `
    <div style="padding: 40px; font-family: monospace;">
      <h1 style="color: red;">❌ React 启动失败</h1>
      <pre style="background: #f5f5f5; padding: 20px; border-radius: 8px;">
${error}
      </pre>
      <p>请检查浏览器控制台（F12）查看详细错误信息</p>
    </div>
  `;
}
