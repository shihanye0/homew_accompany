import React, { memo } from 'react';
import * as echarts from 'echarts';
import ResponsiveChart from './ResponsiveChart';

interface FocusTrendPoint {
  timestamp: number;
  score: number;
}

interface FocusTrendLineChartProps {
  trendData: FocusTrendPoint[];
  averageFocus: number;
  height?: number;
}

// 【性能优化】使用 React.memo 防止不必要的重渲染
const FocusTrendLineChart: React.FC<FocusTrendLineChartProps> = memo(({
  trendData,
  averageFocus,
}) => {
  // 格式化时间
  const formatTime = (timestamp: number) => {
    const date = new Date(timestamp * 1000);
    return `${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`;
  };

  // 准备数据
  const xData = trendData.map(point => formatTime(point.timestamp));
  const yData = trendData.map(point => point.score);

  // 准备基础配置
  const baseOption: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: xData,
    },
    yAxis: {
      type: 'value',
      name: '专注度 (%)',
      min: 0,
      max: 100,
      axisLabel: {
        formatter: '{value}%',
      },
    },
    // Add smooth animation configuration
    animation: true,
    animationDuration: 400,
    animationEasing: 'cubicOut',
    animationDelay: (idx: number) => idx * 10,
    series: [
      {
        name: '专注度',
        type: 'line',
        smooth: true,
        data: yData,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
            { offset: 1, color: 'rgba(24, 144, 255, 0.05)' },
          ]),
        },
        lineStyle: {
          color: '#1890ff',
          width: 2,
        },
        itemStyle: {
          color: '#1890ff',
        },
        // Enable smooth data transitions
        animationDuration: 400,
        animationEasing: 'cubicOut',
        markLine: {
          silent: true,
          symbol: 'none',
          lineStyle: {
            color: '#52c41a',
            type: 'dashed',
            width: 2,
          },
          label: {
            position: 'end',
            formatter: `平均: ${averageFocus}%`,
          },
          data: [
            {
              yAxis: averageFocus,
            },
          ],
          animation: true,
          animationDuration: 400,
        },
      },
    ],
  };

  return <ResponsiveChart data={trendData} baseOption={baseOption} />;
}, (prevProps, nextProps) => {
  // 【性能优化】自定义比较函数 - 只比较关键props
  // 只比较数据长度和平均值，避免深层比较数组
  if (prevProps.trendData.length !== nextProps.trendData.length ||
      prevProps.averageFocus !== nextProps.averageFocus) {
    return false; // 数据变化，需要重新渲染
  }
  // 数据相同，使用 memoized 版本
  return true;
});

export default FocusTrendLineChart;
