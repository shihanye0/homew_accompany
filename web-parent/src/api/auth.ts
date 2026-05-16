import request from '../utils/request';
import type { LoginRequest, LoginResponse, User } from '../types/api';

/**
 * 用户登录
 * 注意: 后端使用 OAuth2PasswordRequestForm，需要 form-data 格式
 */
export const login = (data: LoginRequest): Promise<LoginResponse> => {
  // 将 JSON 转换为 form-data 格式
  const formData = new URLSearchParams();
  formData.append('username', data.username);
  formData.append('password', data.password);
  
  return request.post('/api/v1/auth/login', formData, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
  });
};

/**
 * 用户注册
 */
export const register = (data: {
  username: string;
  password: string;
  phone?: string;
}): Promise<any> => {
  return request.post('/api/v1/auth/register', data);
};

/**
 * 获取当前用户信息
 */
export const getCurrentUser = (): Promise<User> => {
  return request.get('/api/v1/auth/me');
};

/**
 * 刷新 token
 */
export const refreshToken = () => {
  return request.post('/api/v1/auth/refresh');
};
