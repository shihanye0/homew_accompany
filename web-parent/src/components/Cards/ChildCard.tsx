import { Card, Badge, Button, Modal } from 'antd';
import { UserOutlined, DisconnectOutlined } from '@ant-design/icons';
import { useState, memo, useCallback } from 'react';
import { motion } from 'framer-motion';
import { cardStaggerVariants } from '@/config/motion';
import type { Child } from '../../types/api';

interface ChildCardProps {
  child: Child;
  onClick?: () => void;
  onUnbind?: (childId: number) => void;
  delay?: number;
}

// 【性能优化】使用 React.memo + useCallback 防止不必要的重渲染
const ChildCard: React.FC<ChildCardProps> = memo(({ child, onClick, onUnbind, delay = 0 }) => {
  const [isUnbinding, setIsUnbinding] = useState(false);

  // 【性能优化】使用 useCallback 缓存事件处理函数
  const handleUnbind = useCallback((e: React.MouseEvent) => {
    e.stopPropagation();

    Modal.confirm({
      title: '确认解除绑定',
      content: `确定要解除与 ${child.nickname || child.username} 的绑定关系吗？`,
      okText: '确定',
      cancelText: '取消',
      okButtonProps: { danger: true },
      onOk: async () => {
        setIsUnbinding(true);
        try {
          if (onUnbind) {
            await onUnbind(child.id);
          }
        } finally {
          setIsUnbinding(false);
        }
      },
    });
  }, [child.nickname, child.username, child.id, onUnbind]);

  return (
    <motion.div
      variants={cardStaggerVariants}
      initial="initial"
      animate="animate"
      transition={{ delay }}
      whileHover={{ scale: 1.05, transition: { duration: 0.15 } }}
      whileTap={{ scale: 0.98 }}
    >
      <Card
        hoverable
        onClick={onClick}
        className="cursor-pointer transition-all duration-200 hover:shadow-lg dark:bg-surface dark:border-border"
      >
        <div className="text-center">
          <div className="mb-4">
            <Badge
              status={child.is_online ? 'success' : 'default'}
              offset={[-5, 5]}
            >
              <div className="w-16 h-16 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center mx-auto">
                <UserOutlined className="text-3xl text-blue-600 dark:text-blue-400" />
              </div>
            </Badge>
          </div>

          <h3 className="text-lg font-semibold mb-2 text-gray-800 dark:text-text">
            {child.nickname || child.username}
          </h3>

          <div className={`inline-block px-3 py-1 rounded-full text-sm ${
            child.is_online
              ? 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400'
              : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400'
          }`}>
            {child.is_online ? '学习中' : '离线'}
          </div>

          {child.current_session && (
            <div className="mt-3 text-sm text-gray-500 dark:text-textSecondary">
              专注度: {Math.round(child.current_session.avg_focus_score)}%
            </div>
          )}

          <div className="mt-4">
            <motion.div
              whileHover={{ scale: 1.05, transition: { duration: 0.15 } }}
              whileTap={{ scale: 0.95 }}
            >
              <Button
                type="text"
                danger
                size="small"
                icon={<DisconnectOutlined />}
                loading={isUnbinding}
                onClick={handleUnbind}
                className="text-xs"
              >
                解除绑定
              </Button>
            </motion.div>
          </div>
        </div>
      </Card>
    </motion.div>
  );
});

export default ChildCard;
