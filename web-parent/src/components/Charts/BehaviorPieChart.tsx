import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import { useTheme } from '../../contexts/ThemeContext';

interface BehaviorData {
  name: string;
  value: number;
}

interface BehaviorPieChartProps {
  data: BehaviorData[];
  title?: string;
}

const BEHAVIOR_COLORS = ['#f59e0b', '#ef4444', '#8b5cf6', '#3b82f6', '#10b981'];
const BEHAVIOR_LABELS: Record<string, string> = {
  head_down: '低头',
  laying: '趴桌',
  look_around: '东张西望',
  leave_seat: '离座',
  phone_usage: '玩手机',
};

const BehaviorPieChart: React.FC<BehaviorPieChartProps> = ({ data, title = '异常行为分布' }) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const { theme } = useTheme();

  useEffect(() => {
    if (!chartRef.current) return;

    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    const isDark = theme === 'dark';
    const pieData = data.map((item, idx) => ({
      name: BEHAVIOR_LABELS[item.name] || item.name,
      value: item.value,
      itemStyle: { color: BEHAVIOR_COLORS[idx % BEHAVIOR_COLORS.length] },
    }));

    const option: echarts.EChartsOption = {
      title: {
        text: title,
        left: 'center',
        textStyle: { fontSize: 14, color: isDark ? '#e0e0e0' : '#333' },
      },
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c}次 ({d}%)',
      },
      legend: {
        orient: 'vertical',
        right: '5%',
        top: 'middle',
        textStyle: { color: isDark ? '#aaa' : '#666', fontSize: 12 },
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['40%', '55%'],
        avoidLabelOverlap: true,
        itemStyle: { borderRadius: 6, borderColor: isDark ? '#1f1f1f' : '#fff', borderWidth: 2 },
        label: {
          show: true,
          formatter: '{b}\n{d}%',
          color: isDark ? '#ccc' : '#333',
          fontSize: 11,
        },
        emphasis: {
          label: { show: true, fontSize: 14, fontWeight: 'bold' },
          itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.3)' },
        },
        data: pieData,
      }],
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

  return <div ref={chartRef} style={{ width: '100%', height: 300 }} />;
};

export default BehaviorPieChart;
