import { useEffect, useRef, useState } from 'react';
import * as echarts from 'echarts';

interface FocusChartProps {
  value: number;
  height?: number;
}

const FocusChart: React.FC<FocusChartProps> = ({ value, height }) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const [containerWidth, setContainerWidth] = useState(0);

  // 监听容器大小变化
  useEffect(() => {
    if (!chartRef.current) return;
    
    const resizeObserver = new ResizeObserver((entries) => {
      const width = entries[0].contentRect.width;
      setContainerWidth(width);
    });
    
    resizeObserver.observe(chartRef.current);
    
    return () => {
      resizeObserver.disconnect();
    };
  }, []);

  useEffect(() => {
    if (!chartRef.current || containerWidth === 0) return;

    // 初始化图表
    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    // 根据容器宽度调整字体大小
    const isMobile = containerWidth < 768;
    const fontSize = isMobile ? 10 : 12;
    const detailFontSize = isMobile ? 20 : 24;
    
    // 计算响应式高度
    const chartHeight = height || (containerWidth < 768 ? 200 : 250);

    // 配置仪表盘
    const option: echarts.EChartsOption = {
      // Add smooth animation configuration
      animation: true,
      animationDuration: 400, // 400ms for data transitions
      animationEasing: 'cubicOut',
      series: [
        {
          type: 'gauge',
          startAngle: 180,
          endAngle: 0,
          min: 0,
          max: 100,
          splitNumber: 10,
          axisLine: {
            lineStyle: {
              width: isMobile ? 15 : 20,
              color: [
                [0.6, '#f5222d'],
                [0.75, '#faad14'],
                [0.9, '#1890ff'],
                [1, '#52c41a'],
              ],
            },
          },
          pointer: {
            itemStyle: {
              color: 'auto',
            },
          },
          axisTick: {
            distance: -20,
            length: isMobile ? 4 : 5,
            lineStyle: {
              color: '#fff',
              width: 1,
            },
          },
          splitLine: {
            distance: -20,
            length: isMobile ? 15 : 20,
            lineStyle: {
              color: '#fff',
              width: 2,
            },
          },
          axisLabel: {
            color: 'auto',
            distance: isMobile ? 25 : 30,
            fontSize: fontSize,
          },
          detail: {
            valueAnimation: true,
            formatter: '{value}%',
            color: 'auto',
            fontSize: detailFontSize,
            offsetCenter: [0, '70%'],
          },
          data: [
            {
              value: value,
              name: '专注度',
            },
          ],
        },
      ],
    };

    chartInstance.current.setOption(option);
    
    // 设置图表高度
    chartRef.current.style.height = `${chartHeight}px`;
    chartInstance.current.resize();

  }, [value, containerWidth, height]);

  // 清理
  useEffect(() => {
    return () => {
      if (chartInstance.current) {
        chartInstance.current.dispose();
        chartInstance.current = null;
      }
    };
  }, []);

  return <div ref={chartRef} style={{ width: '100%' }} />;
};

export default FocusChart;
