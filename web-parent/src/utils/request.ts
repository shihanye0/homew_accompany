import axios from 'axios';
import type { AxiosInstance, AxiosResponse, AxiosError } from 'axios';

// 用于静态上下文外显示错误提示（不使用antd静态message，避免警告）
let messageApi: any = null;

/**
 * 设置message API实例（从 App.useApp() 获取）
 */
export function setMessageApi(api: any) {
  messageApi = api;
}

function showError(msg: string) {
  if (messageApi) {
    messageApi.error(msg);
  } else {
    console.error('[Request Error]', msg);
  }
}

// 重试配置
interface RetryConfig {
  maxAttempts: number;
  baseDelay: number;
  maxDelay: number;
  backoffMultiplier: number;
}

const defaultRetryConfig: RetryConfig = {
  maxAttempts: 3,
  baseDelay: 1000,        // 1 second
  maxDelay: 8000,         // 8 seconds
  backoffMultiplier: 2,   // Exponential backoff
};

// 创建 axios 实例
const request: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    // 从 localStorage 获取 token
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    console.error('请求错误:', error);
    return Promise.reject(error);
  }
);

// 响应拦截器
request.interceptors.response.use(
  (response: AxiosResponse) => {
    return response.data;
  },
  async (error: AxiosError) => {
    const originalRequest = error.config as any;
    
    if (error.response) {
      const { status, data } = error.response;
      
      // Handle 401 errors with token refresh
      if (status === 401 && !originalRequest._retry) {
        originalRequest._retry = true;
        
        try {
          // Try to refresh token
          const refreshToken = localStorage.getItem('refresh_token');
          if (refreshToken) {
            const response = await axios.post(
              `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/api/v1/auth/refresh`,
              { refresh_token: refreshToken }
            );
            
            const { access_token } = response.data;
            localStorage.setItem('access_token', access_token);
            
            // Retry original request with new token
            originalRequest.headers.Authorization = `Bearer ${access_token}`;
            return request(originalRequest);
          }
        } catch (refreshError) {
          // Refresh failed, redirect to login
          console.error('Token refresh failed:', refreshError);
        }
        
        // If refresh failed or no refresh token, redirect to login
        showError('登录已过期，请重新登录');
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
        return Promise.reject(error);
      }
      
      // Transform errors to user-friendly Chinese messages
      let errorMessage: string;
      switch (status) {
        case 400:
          errorMessage = (data as any)?.detail || '请求参数错误';
          break;
        case 403:
          errorMessage = '无权访问此数据';
          break;
        case 404:
          errorMessage = '请求的资源不存在';
          break;
        case 500:
          errorMessage = '服务器错误，请稍后重试';
          break;
        case 502:
          errorMessage = '网关错误，服务暂时不可用';
          break;
        case 503:
          errorMessage = '服务暂时不可用，请稍后重试';
          break;
        case 504:
          errorMessage = '请求超时，请稍后重试';
          break;
        default:
          errorMessage = (data as any)?.detail || '请求失败';
      }
      
      showError(errorMessage);
    } else if (error.request) {
      // Network error
      showError('网络连接失败，请检查网络设置');
    } else {
      // Request configuration error
      showError('请求配置错误');
    }
    
    return Promise.reject(error);
  }
);

/**
 * 带重试的请求函数
 * @param fetchFn 要执行的请求函数
 * @param config 重试配置
 * @returns Promise with the response data
 */
export async function fetchWithRetry<T>(
  fetchFn: () => Promise<T>,
  config: RetryConfig = defaultRetryConfig
): Promise<T> {
  let lastError: Error;
  
  for (let attempt = 0; attempt < config.maxAttempts; attempt++) {
    try {
      return await fetchFn();
    } catch (error: any) {
      lastError = error;
      
      // Don't retry on auth errors (401, 403)
      if (error.response?.status === 401 || error.response?.status === 403) {
        throw error;
      }
      
      // Calculate delay with exponential backoff
      const delay = Math.min(
        config.baseDelay * Math.pow(config.backoffMultiplier, attempt),
        config.maxDelay
      );
      
      // Wait before retry (except on last attempt)
      if (attempt < config.maxAttempts - 1) {
        console.log(`请求失败，${delay}ms 后重试 (尝试 ${attempt + 1}/${config.maxAttempts})`);
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }
  }
  
  throw lastError!;
}

/**
 * 获取用户友好的错误消息
 * @param error 错误对象
 * @returns 用户友好的错误消息
 */
export function getErrorMessage(error: any): string {
  if (error.response) {
    const { status, data } = error.response;
    
    switch (status) {
      case 401:
        return '登录已过期，请重新登录';
      case 403:
        return '无权访问此数据';
      case 404:
        return '数据不存在';
      case 500:
        return '服务器错误，请稍后重试';
      default:
        return data?.detail || '请求失败';
    }
  } else if (error.request) {
    return '网络连接失败，请检查网络设置';
  } else {
    return '请求配置错误';
  }
}

export default request;
