import React, { memo } from 'react';
import * as echarts from 'echarts';
import ResponsiveChart from './ResponsiveChart';

interface PostureDistributionChartProps {
  distribution: Record<string, number>;
  height?: number;
}

// 【性能优化】使用 React.memo 防止不必要的重渲染
const PostureDistributionChart: React.FC<PostureDistributionChartProps> = memo(({
  distribution,
}) => {
  // 转换数据格式
  const data = Object.entries(distribution).map(([name, value]) => ({
    name,
    value: Math.round(value * 100), // 转换为百分比
  }));

  // 姿态颜色映射
  const colorMap: Record<string, string> = {
    '正常': '#52c41a',
    '低头': '#faad14',
    '趴桌': '#f5222d',
    '向左张望': '#1890ff',
    '向右张望': '#1890ff',
    '离座': '#ff4d4f',
    '未检测': '#d9d9d9',
  };

  // 准备基础配置
  const baseOption: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow',
      },
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: data.map(item => item.name),
    },
    yAxis: {
      type: 'value',
      name: '占比 (%)',
      max: 100,
      axisLabel: {
        formatter: '{value}%',
      },
    },
    // Add smooth animation configuration
    animation: true,
    animationDuration: 400,
    animationEasing: 'cubicOut',
    animationDelay: (idx: number) => idx * 50, // Stagger bars
    series: [
      {
        type: 'bar',
        data: data.map(item => ({
          value: item.value,
          itemStyle: {
            color: colorMap[item.name] || '#1890ff',
          },
        })),
        barWidth: '60%',
        label: {
          show: true,
          position: 'top',
          formatter: '{c}%',
          fontSize: 12,
        },
        // Enable smooth data transitions
        animationDuration: 400,
        animationEasing: 'elasticOut',
      },
    ],
  };

  return <ResponsiveChart data={data} baseOption={baseOption} />;
}, (prevProps, nextProps) => {
  // 【性能优化】自定义比较函数 - 只比较分布数据
  const prevKeys = Object.keys(prevProps.distribution);
  const nextKeys = Object.keys(nextProps.distribution);

  // 键数量不同，需要重新渲染
  if (prevKeys.length !== nextKeys.length) return false;

  // 比较每个键的值
  for (const key of prevKeys) {
    if (prevProps.distribution[key] !== nextProps.distribution[key]) {
      return false;
    }
  }
  return true; // 数据相同，使用 memoized 版本
});

export default PostureDistributionChart;
