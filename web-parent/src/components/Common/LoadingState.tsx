import React from 'react';
import { Skeleton, Card, Row, Col } from 'antd';

export type LoadingStateVariant = 'dashboard' | 'analysis' | 'calendar';

interface LoadingStateProps {
  variant: LoadingStateVariant;
}

/**
 * Dashboard 加载骨架屏
 */
const DashboardSkeleton: React.FC = () => (
  <div className="space-y-6">
    <Row gutter={[16, 16]}>
      <Col xs={24} sm={8}>
        <Card>
          <Skeleton active paragraph={{ rows: 2 }} />
        </Card>
      </Col>
      <Col xs={24} sm={8}>
        <Card>
          <Skeleton active paragraph={{ rows: 2 }} />
        </Card>
      </Col>
      <Col xs={24} sm={8}>
        <Card>
          <Skeleton active paragraph={{ rows: 2 }} />
        </Card>
      </Col>
    </Row>
    
    <Card>
      <Skeleton active paragraph={{ rows: 4 }} />
    </Card>
  </div>
);

/**
 * Analysis 加载骨架屏
 */
const AnalysisSkeleton: React.FC = () => (
  <div className="space-y-6">
    <Card>
      <Skeleton active paragraph={{ rows: 1 }} />
      <div className="mt-4">
        <Row gutter={[16, 16]}>
          <Col xs={24} md={8}>
            <Skeleton.Button active block style={{ height: 100 }} />
          </Col>
          <Col xs={24} md={8}>
            <Skeleton.Button active block style={{ height: 100 }} />
          </Col>
          <Col xs={24} md={8}>
            <Skeleton.Button active block style={{ height: 100 }} />
          </Col>
        </Row>
      </div>
      <div className="mt-6">
        <Skeleton.Button active block style={{ height: 200 }} />
      </div>
    </Card>
    
    <Card>
      <Skeleton active paragraph={{ rows: 3 }} />
    </Card>
  </div>
);

/**
 * Calendar 加载骨架屏
 */
const CalendarSkeleton: React.FC = () => (
  <Card>
    <Skeleton active paragraph={{ rows: 1 }} />
    <div className="mt-4 grid grid-cols-7 gap-2">
      {Array.from({ length: 35 }).map((_, index) => (
        <Skeleton.Button
          key={index}
          active
          block
          style={{ height: 80 }}
        />
      ))}
    </div>
  </Card>
);

/**
 * 加载状态组件
 * 为不同页面提供骨架屏加载效果
 */
const LoadingState: React.FC<LoadingStateProps> = ({ variant }) => {
  switch (variant) {
    case 'dashboard':
      return <DashboardSkeleton />;
    case 'analysis':
      return <AnalysisSkeleton />;
    case 'calendar':
      return <CalendarSkeleton />;
    default:
      return <Skeleton active />;
  }
};

export default LoadingState;
