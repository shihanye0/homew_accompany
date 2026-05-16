import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import { useTheme } from '../../contexts/ThemeContext';

interface HeatmapDataItem {
  day: string;
  hour: number;
  duration: number; // 分钟
}

interface StudyHeatmapProps {
  data: HeatmapDataItem[];
  title?: string;
}

const DAYS = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'];
const HOURS = Array.from({ length: 14 }, (_, i) => `${i + 8}:00`); // 8:00-21:00

const StudyHeatmap: React.FC<StudyHeatmapProps> = ({ data, title = '本周学习时段分布' }) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const { theme } = useTheme();

  useEffect(() => {
    if (!chartRef.current) return;

    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    const isDark = theme === 'dark';

    // 转换数据为 [hourIndex, dayIndex, value] 格式
    const heatmapData = data.map(item => {
      const dayIdx = DAYS.indexOf(item.day);
      const hourIdx = item.hour - 8;
      return [hourIdx >= 0 ? hourIdx : 0, dayIdx >= 0 ? dayIdx : 0, item.duration || 0];
    });

    const maxVal = Math.max(...heatmapData.map(d => d[2]), 1);

    const option: echarts.EChartsOption = {
      title: {
        text: title,
        left: 'center',
        textStyle: { fontSize: 14, color: isDark ? '#e0e0e0' : '#333' },
      },
      tooltip: {
        position: 'top',
        formatter: (params: any) => {
          const [hourIdx, dayIdx, val] = params.data;
          return `${DAYS[dayIdx]} ${HOURS[hourIdx]}<br/>学习 <b>${val}</b> 分钟`;
        },
      },
/* PLACEHOLDER_HEATMAP_OPTIONS */
      grid: {
        left: '12%',
        right: '8%',
        bottom: '15%',
        top: '15%',
      },
      xAxis: {
        type: 'category',
        data: HOURS,
        splitArea: { show: true },
        axisLabel: { color: isDark ? '#aaa' : '#666', fontSize: 11 },
      },
      yAxis: {
        type: 'category',
        data: DAYS,
        splitArea: { show: true },
        axisLabel: { color: isDark ? '#aaa' : '#666', fontSize: 12 },
      },
      visualMap: {
        min: 0,
        max: maxVal,
        calculable: true,
        orient: 'horizontal',
        left: 'center',
        bottom: 0,
        itemWidth: 12,
        itemHeight: 100,
        textStyle: { color: isDark ? '#aaa' : '#666', fontSize: 11 },
        inRange: {
          color: isDark
            ? ['#1a1a2e', '#16213e', '#0f3460', '#533483', '#e94560']
            : ['#f0f7ff', '#bae0ff', '#69b1ff', '#2563eb', '#1d4ed8'],
        },
      },
      series: [{
        type: 'heatmap',
        data: heatmapData,
        label: { show: false },
        emphasis: {
          itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.3)' },
        },
      }],
      animation: true,
      animationDuration: 400,
      animationEasing: 'cubicOut',
    };

    chartInstance.current.setOption(option, true);
    chartInstance.current.resize();

    return () => {};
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

export default StudyHeatmap;
