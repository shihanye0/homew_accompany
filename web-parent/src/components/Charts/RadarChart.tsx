import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import { useTheme } from '../../contexts/ThemeContext';

interface RadarChartProps {
  focusScore: number;      // 平均专注度 0-100
  studyHours: number;      // 学习时长（小时），映射到0-100
  postureScore: number;    // 姿态质量 0-100
  efficiencyScore: number; // 效率得分 0-100
  healthScore: number;     // 健康得分 0-100
  title?: string;
}

const RadarChart: React.FC<RadarChartProps> = ({
  focusScore, studyHours, postureScore, efficiencyScore, healthScore,
  title = '综合能力评估',
}) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const { theme } = useTheme();

  useEffect(() => {
    if (!chartRef.current) return;

    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    const isDark = theme === 'dark';
    // 学习时长映射：10小时=100分
    const studyScore = Math.min(100, (studyHours / 10) * 100);

    const option: echarts.EChartsOption = {
      title: {
        text: title,
        left: 'center',
        textStyle: { fontSize: 14, color: isDark ? '#e0e0e0' : '#333' },
      },
      tooltip: {
        trigger: 'item',
      },
      radar: {
        indicator: [
          { name: '专注度', max: 100 },
          { name: '学习时长', max: 100 },
          { name: '姿态质量', max: 100 },
          { name: '学习效率', max: 100 },
          { name: '健康评分', max: 100 },
        ],
        shape: 'polygon',
        splitNumber: 4,
        axisName: {
          color: isDark ? '#bbb' : '#555',
          fontSize: 12,
        },
        splitLine: {
          lineStyle: { color: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)' },
        },
        splitArea: {
          areaStyle: {
            color: isDark
              ? ['rgba(37,99,235,0.05)', 'rgba(37,99,235,0.1)']
              : ['rgba(37,99,235,0.02)', 'rgba(37,99,235,0.06)'],
          },
        },
        axisLine: {
          lineStyle: { color: isDark ? 'rgba(255,255,255,0.15)' : 'rgba(0,0,0,0.15)' },
        },
      },
      series: [{
        type: 'radar',
        data: [{
          value: [
            Math.round(focusScore),
            Math.round(studyScore),
            Math.round(postureScore),
            Math.round(efficiencyScore),
            Math.round(healthScore),
          ],
          name: '本周表现',
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(37,99,235,0.4)' },
              { offset: 1, color: 'rgba(37,99,235,0.1)' },
            ]),
          },
          lineStyle: { color: '#2563eb', width: 2 },
          itemStyle: { color: '#2563eb' },
        }],
        emphasis: {
          lineStyle: { width: 3 },
        },
      }],
      animation: true,
      animationDuration: 400,
      animationEasing: 'cubicOut',
    };

    chartInstance.current.setOption(option, true);
    chartInstance.current.resize();
  }, [focusScore, studyHours, postureScore, efficiencyScore, healthScore, theme, title]);

  useEffect(() => {
    const handleResize = () => chartInstance.current?.resize();
    window.addEventListener('resize', handleResize);
    return () => {
      window.removeEventListener('resize', handleResize);
      chartInstance.current?.dispose();
      chartInstance.current = null;
    };
  }, []);

  return <div ref={chartRef} style={{ width: '100%', height: 320 }} />;
};

export default RadarChart;
