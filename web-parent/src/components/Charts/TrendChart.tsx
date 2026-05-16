import React, { memo } from 'react';
import * as echarts from 'echarts';
import type { ChartData } from '../../types/models';
import ResponsiveChart from './ResponsiveChart';

interface TrendChartProps {
  data: ChartData[];
  title?: string;
  height?: number;
  seriesName?: string;
}

// 【性能优化】使用 React.memo 防止不必要的重渲染
const TrendChart: React.FC<TrendChartProps> = memo(({ data, title, seriesName }) => {
  // 准备基础配置
  const baseOption: echarts.EChartsOption = {
    title: {
      text: title,
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'normal',
      },
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
      },
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.map(item => item.label || item.date),
    },
    yAxis: {
      type: 'value',
    },
    // Add smooth animation configuration
    animation: true,
    animationDuration: 400,
    animationEasing: 'cubicOut',
    animationDelay: (idx: number) => idx * 10, // Stagger animation for data points
    series: [
      {
        name: seriesName ?? '学习时长',
        type: 'line',
        smooth: true,
        data: data.map(item => item.value),
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(37, 99, 235, 0.3)' },
            { offset: 1, color: 'rgba(37, 99, 235, 0.05)' },
          ]),
        },
        lineStyle: {
          color: '#2563EB',
          width: 2,
        },
        itemStyle: {
          color: '#2563EB',
        },
        // Enable smooth data transitions
        animationDuration: 400,
        animationEasing: 'cubicOut',
      },
    ],
  };

  return <ResponsiveChart data={data} baseOption={baseOption} />;
}, (prevProps, nextProps) => {
  // 【性能优化】自定义比较函数 - 只有数据变化时才重渲染
  return prevProps.data === nextProps.data && prevProps.title === nextProps.title;
});

export default TrendChart;
