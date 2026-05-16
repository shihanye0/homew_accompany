import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import { useTheme } from '../../contexts/ThemeContext';

interface WeekCompareData {
  thisWeek: { duration: number; focusScore: number };
  lastWeek: { duration: number; focusScore: number };
}

interface WeekCompareChartProps {
  data: WeekCompareData;
  title?: string;
}

const WeekCompareChart: React.FC<WeekCompareChartProps> = ({ data, title = '周数据对比' }) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const { theme } = useTheme();

  useEffect(() => {
    if (!chartRef.current) return;

    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    const isDark = theme === 'dark';
    const thisWeekHours = Math.round((data.thisWeek.duration / 3600) * 10) / 10;
    const lastWeekHours = Math.round((data.lastWeek.duration / 3600) * 10) / 10;

    const option: echarts.EChartsOption = {
      title: {
        text: title,
        left: 'center',
        textStyle: { fontSize: 14, color: isDark ? '#e0e0e0' : '#333' },
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' },
      },
      legend: {
        data: ['本周', '上周'],
        bottom: 0,
        textStyle: { color: isDark ? '#aaa' : '#666', fontSize: 12 },
      },
      grid: {
        left: '8%',
        right: '8%',
        bottom: '15%',
        top: '18%',
        containLabel: true,
      },
      xAxis: {
        type: 'category',
        data: ['学习时长(h)', '专注度(%)'],
        axisLabel: { color: isDark ? '#aaa' : '#666', fontSize: 12 },
        axisLine: { lineStyle: { color: isDark ? '#444' : '#ddd' } },
      },
      yAxis: {
        type: 'value',
        axisLabel: { color: isDark ? '#aaa' : '#666' },
        splitLine: { lineStyle: { color: isDark ? 'rgba(255,255,255,0.06)' : '#f0f0f0' } },
      },
      series: [
        {
          name: '本周',
          type: 'bar',
          barWidth: '30%',
          data: [thisWeekHours, Math.round(data.thisWeek.focusScore)],
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#3b82f6' },
              { offset: 1, color: '#2563eb' },
            ]),
            borderRadius: [4, 4, 0, 0],
          },
        },
        {
          name: '上周',
          type: 'bar',
          barWidth: '30%',
          data: [lastWeekHours, Math.round(data.lastWeek.focusScore)],
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#94a3b8' },
              { offset: 1, color: '#64748b' },
            ]),
            borderRadius: [4, 4, 0, 0],
          },
        },
      ],
      animation: true,
      animationDuration: 400,
      animationEasing: 'cubicOut',
    };

    chartInstance.current.setOption(option, true);
    chartInstance.current.resize();
  }, [data, theme, title]);

  useEffect(() => {
    const handleResize = () => chartInstance.current?.resize();
    window.addEventListener('resize', handleResize);
    return () => {
      window.removeEventListener('resize', handleResize);
      chartInstance.current?.dispose();
      chartInstance.current = null;
    };
  }, []);

  return <div ref={chartRef} style={{ width: '100%', height: 280 }} />;
};

export default WeekCompareChart;
