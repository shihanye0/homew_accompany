import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Form, Input, Button, Card, App } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import { useAuthStore } from '../../store/authStore';

const Login = () => {
  const { message } = App.useApp();
  const navigate = useNavigate();
  const login = useAuthStore((state) => state.login);
  const [loading, setLoading] = useState(false);

  const onFinish = async (values: { username: string; password: string }) => {
    setLoading(true);
    try {
      await login(values.username, values.password);
      message.success('登录成功！正在跳转...');
      navigate('/');
    } catch (error: any) {
      console.error('登录失败:', error);
      
      // 提取错误信息
      let errorMsg = '登录失败，请重试';
      if (error.response) {
        // 服务器返回错误
        if (error.response.status === 401) {
          errorMsg = '用户名或密码错误';
        } else if (error.response.status === 422) {
          errorMsg = '请求格式错误，请检查输入';
        } else if (error.response.data?.detail) {
          errorMsg = error.response.data.detail;
        }
      } else if (error.request) {
        // 请求发送但无响应
        errorMsg = '无法连接到服务器，请检查网络';
      } else {
        // 其他错误
        errorMsg = error.message || '登录失败，请重试';
      }
      
      message.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100">
      <Card className="w-full max-w-md shadow-2xl rounded-2xl">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            作业陪伴系统
          </h1>
          <p className="text-gray-500">家长端 - 关注孩子成长每一步</p>
        </div>

        <Form
          name="login"
          onFinish={onFinish}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="username"
            rules={[{ required: true, message: '请输入用户名' }]}
          >
            <Input
              prefix={<UserOutlined className="text-gray-400" />}
              placeholder="用户名"
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: '请输入密码' }]}
          >
            <Input.Password
              prefix={<LockOutlined className="text-gray-400" />}
              placeholder="密码"
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              loading={loading}
              className="w-full h-12 text-lg font-medium bg-primary hover:bg-blue-600"
            >
              登录
            </Button>
          </Form.Item>
        </Form>

        <div className="text-center text-sm text-gray-500">
          <span>还没有账号？</span>
          <Link to="/register" className="text-primary hover:text-blue-600 ml-1">
            立即注册
          </Link>
        </div>
      </Card>
    </div>
  );
};

export default Login;
