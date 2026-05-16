import React from 'react';
import { Empty, Button } from 'antd';
import { 
  UserAddOutlined, 
  FileTextOutlined, 
  CalendarOutlined, 
  ClockCircleOutlined 
} from '@ant-design/icons';

export type EmptyStateVariant = 
  | 'no-children'
  | 'no-data-today'
  | 'no-data-week'
  | 'never-used';

interface EmptyStateProps {
  variant: EmptyStateVariant;
  onAction?: () => void;
  actionText?: string;
  customTitle?: string;
  customDescription?: string;
}

const variantConfig: Record<EmptyStateVariant, {
  icon: React.ReactNode;
  title: string;
  description: string;
  defaultActionText?: string;
}> = {
  'no-children': {
    icon: <UserAddOutlined style={{ fontSize: 48, color: '#1890ff' }} />,
    title: '暂无孩子信息',
    description: '请先绑定孩子账号，即可查看学习数据',
    defaultActionText: '立即绑定'
  },
  'no-data-today': {
    icon: <FileTextOutlined style={{ fontSize: 48, color: '#52c41a' }} />,
    title: '今日暂无学习记录',
    description: '孩子今天还没有开始学习，或者学习数据正在同步中',
  },
  'no-data-week': {
    icon: <CalendarOutlined style={{ fontSize: 48, color: '#faad14' }} />,
    title: '本周暂无学习数据',
    description: '本周还没有学习记录，鼓励孩子开始学习吧',
  },
  'never-used': {
    icon: <ClockCircleOutlined style={{ fontSize: 48, color: '#8c8c8c' }} />,
    title: '孩子尚未开始使用',
    description: '孩子还没有使用学习监控系统，请确保孩子端已登录并开始学习',
  }
};

/**
 * 空状态组件
 * 用于显示各种空数据场景的友好提示
 */
const EmptyState: React.FC<EmptyStateProps> = ({
  variant,
  onAction,
  actionText,
  customTitle,
  customDescription
}) => {
  const config = variantConfig[variant];
  
  return (
    <div className="flex items-center justify-center py-12">
      <Empty
        image={config.icon}
        styles={{
          image: {
            height: 60,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center'
          }
        }}
        description={
          <div className="text-center">
            <div className="text-lg font-medium text-gray-800 mb-2">
              {customTitle || config.title}
            </div>
            <div className="text-sm text-gray-500">
              {customDescription || config.description}
            </div>
          </div>
        }
      >
        {onAction && (
          <Button type="primary" onClick={onAction}>
            {actionText || config.defaultActionText || '操作'}
          </Button>
        )}
      </Empty>
    </div>
  );
};

export default EmptyState;
