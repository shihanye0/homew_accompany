import React, { useState } from 'react';
import { Result, Button } from 'antd';
import { motion } from 'framer-motion';
import { 
  CloseCircleOutlined, 
  DisconnectOutlined, 
  LockOutlined,
  ReloadOutlined 
} from '@ant-design/icons';
import { DURATIONS, EASINGS } from '@/config/motion';

export type ErrorType = 'network' | 'auth' | 'server' | 'unknown';

interface ErrorStateProps {
  type?: ErrorType;
  message?: string;
  onRetry?: () => void | Promise<void>;
  showRetry?: boolean;
}

const errorConfig: Record<ErrorType, {
  icon: React.ReactNode;
  title: string;
  defaultMessage: string;
  status: 'error' | 'warning' | '403' | '404' | '500';
  guidance: string;
}> = {
  network: {
    icon: <DisconnectOutlined style={{ fontSize: 72, color: '#faad14' }} />,
    title: '网络连接失败',
    defaultMessage: '无法连接到服务器，请检查网络设置后重试',
    status: 'warning',
    guidance: '请检查您的网络连接，确保设备已连接到互联网'
  },
  auth: {
    icon: <LockOutlined style={{ fontSize: 72, color: '#ff4d4f' }} />,
    title: '认证失败',
    defaultMessage: '登录已过期，请重新登录',
    status: '403',
    guidance: '您的登录会话已过期，请返回登录页面重新登录'
  },
  server: {
    icon: <CloseCircleOutlined style={{ fontSize: 72, color: '#ff4d4f' }} />,
    title: '服务器错误',
    defaultMessage: '服务器暂时无法处理请求，请稍后重试',
    status: '500',
    guidance: '服务器遇到了问题，请稍后再试或联系技术支持'
  },
  unknown: {
    icon: <CloseCircleOutlined style={{ fontSize: 72, color: '#8c8c8c' }} />,
    title: '加载失败',
    defaultMessage: '数据加载失败，请重试',
    status: 'error',
    guidance: '数据加载时出现问题，请点击重试按钮'
  }
};

const shakeVariants = {
  initial: { x: 0 },
  shake: {
    x: [-10, 10, -10, 10, -5, 5, 0],
    transition: {
      duration: 0.5,
      ease: 'easeInOut' as const
    }
  }
};

const fadeInVariants = {
  initial: { 
    opacity: 0,
    y: 20
  },
  animate: { 
    opacity: 1,
    y: 0,
    transition: { 
      duration: DURATIONS.normal,
      ease: EASINGS.easeOut
    }
  }
};

/**
 * 错误状态组件
 */
const ErrorState: React.FC<ErrorStateProps> = ({
  type = 'unknown',
  message,
  onRetry,
  showRetry = true
}) => {
  const [retrying, setRetrying] = useState(false);
  const config = errorConfig[type];

  const handleRetry = async () => {
    if (!onRetry) return;
    
    setRetrying(true);
    try {
      await onRetry();
    } finally {
      setRetrying(false);
    }
  };

  return (
    <motion.div 
      className="flex items-center justify-center py-12"
      variants={shakeVariants}
      initial="initial"
      animate="shake"
    >
      <motion.div
        variants={fadeInVariants}
        initial="initial"
        animate="animate"
      >
        <Result
          icon={config.icon}
          title={config.title}
          subTitle={
            <div className="space-y-2">
              <p>{message || config.defaultMessage}</p>
              <p className="text-sm text-gray-500">{config.guidance}</p>
            </div>
          }
          extra={
            showRetry && onRetry && (
              <motion.div
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Button
                  type="primary"
                  icon={<ReloadOutlined spin={retrying} />}
                  onClick={handleRetry}
                  loading={retrying}
                  size="large"
                >
                  {retrying ? '重试中...' : '重试'}
                </Button>
              </motion.div>
            )
          }
        />
      </motion.div>
    </motion.div>
  );
};

export default ErrorState;
