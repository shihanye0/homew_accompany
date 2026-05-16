import { Component } from 'react';
import type { ErrorInfo, ReactNode } from 'react';
import { motion } from 'framer-motion';
import { Result, Button } from 'antd';
import { BugOutlined, ReloadOutlined, HomeOutlined } from '@ant-design/icons';
import { DURATIONS, EASINGS } from '@/config/motion';

interface ErrorBoundaryProps {
  children: ReactNode;
  fallback?: ReactNode;
  onReset?: () => void;
  showDetails?: boolean;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
  errorInfo: ErrorInfo | null;
}

// 淡入动画变体
const fadeInVariants = {
  initial: { 
    opacity: 0,
    scale: 0.95
  },
  animate: { 
    opacity: 1,
    scale: 1,
    transition: { 
      duration: DURATIONS.normal,
      ease: EASINGS.easeOut
    }
  }
};

/**
 * 错误边界组件
 * 捕获React组件树中的JavaScript错误，显示友好的错误UI
 */
class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null
    };
  }

  static getDerivedStateFromError(error: Error): Partial<ErrorBoundaryState> {
    return {
      hasError: true,
      error
    };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo): void {
    this.setState({
      error,
      errorInfo
    });
  }

  handleReset = (): void => {
    const { onReset } = this.props;

    this.setState({
      hasError: false,
      error: null,
      errorInfo: null
    });

    if (onReset) {
      onReset();
    }
  };

  handleGoHome = (): void => {
    window.location.href = '/';
  };

  render(): ReactNode {
    const { hasError, error, errorInfo } = this.state;
    const { children, fallback, showDetails = false } = this.props;

    if (hasError) {
      if (fallback) {
        return fallback;
      }
      return (
        <motion.div
          className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900 p-4"
          variants={fadeInVariants}
          initial="initial"
          animate="animate"
        >
          <div className="max-w-2xl w-full">
            <Result
              icon={<BugOutlined style={{ fontSize: 72, color: '#ff4d4f' }} />}
              title="页面出错了"
              subTitle={
                <div className="space-y-4">
                  <p className="text-gray-600 dark:text-gray-400">
                    抱歉，页面遇到了一个错误。您可以尝试刷新页面或返回首页。
                  </p>
                  
                  {showDetails && error && (
                    <div className="mt-4 p-4 bg-red-50 dark:bg-red-900/20 rounded-lg text-left">
                      <p className="text-sm font-semibold text-red-800 dark:text-red-300 mb-2">
                        错误详情：
                      </p>
                      <pre className="text-xs text-red-700 dark:text-red-400 overflow-auto max-h-40">
                        {error.toString()}
                      </pre>
                      {errorInfo && (
                        <details className="mt-2">
                          <summary className="text-xs text-red-600 dark:text-red-400 cursor-pointer">
                            查看堆栈信息
                          </summary>
                          <pre className="text-xs text-red-700 dark:text-red-400 mt-2 overflow-auto max-h-60">
                            {errorInfo.componentStack}
                          </pre>
                        </details>
                      )}
                    </div>
                  )}
                </div>
              }
              extra={
                <div className="flex gap-3 justify-center">
                  <motion.div
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <Button
                      type="primary"
                      icon={<ReloadOutlined />}
                      onClick={this.handleReset}
                      size="large"
                    >
                      重新加载
                    </Button>
                  </motion.div>
                  
                  <motion.div
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <Button
                      icon={<HomeOutlined />}
                      onClick={this.handleGoHome}
                      size="large"
                    >
                      返回首页
                    </Button>
                  </motion.div>
                </div>
              }
            />
          </div>
        </motion.div>
      );
    }

    return children;
  }
}

export default ErrorBoundary;
