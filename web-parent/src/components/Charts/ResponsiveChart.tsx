import React, { useEffect, useRef, useState } from 'react';
import * as echarts from 'echarts';
import { ChartConfigCalculator } from '../../utils/chartConfig';
import { useTheme } from '../../contexts/ThemeContext';
import { applyChartTheme } from '../../utils/chartTheme';

interface ResponsiveChartProps {
  data: any[];
  baseOption: any;
  className?: string;
  onError?: (error: Error) => void;
}

export const ResponsiveChart: React.FC<ResponsiveChartProps> = ({
  data,
  baseOption,
  className = '',
  onError
}) => {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);
  const [containerWidth, setContainerWidth] = useState(0);
  const [error, setError] = useState<Error | null>(null);
  const resizeTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const { theme } = useTheme();
  const errorRef = useRef<Error | null>(null);

  useEffect(() => {
    if (!chartRef.current) return;

    const resizeObserver = new ResizeObserver((entries) => {
      const width = entries[0].contentRect.width;

      if (resizeTimeoutRef.current) {
        clearTimeout(resizeTimeoutRef.current);
      }

      resizeTimeoutRef.current = setTimeout(() => {
        setContainerWidth(width);
      }, 100);
    });

    resizeObserver.observe(chartRef.current);

    return () => {
      resizeObserver.disconnect();
      if (resizeTimeoutRef.current) {
        clearTimeout(resizeTimeoutRef.current);
      }
    };
  }, []);

  useEffect(() => {
    if (!chartRef.current || containerWidth === 0) return;

    try {
      if (!chartInstance.current) {
        chartInstance.current = echarts.init(chartRef.current);
      }

      const responsiveOption = ChartConfigCalculator.generateChartOption(
        data,
        containerWidth,
        baseOption
      );

      const themedOption = applyChartTheme(responsiveOption, theme);

      const height = ChartConfigCalculator.calculateChartHeight(containerWidth);
      chartRef.current.style.height = `${height}px`;

      chartInstance.current.setOption(themedOption, {
        notMerge: false,
        lazyUpdate: false,
        silent: false,
      });
      chartInstance.current.resize();

      // 清除错误状态
      if (errorRef.current) {
        errorRef.current = null;
        setError(null);
      }

    } catch (err) {
      const chartError = err instanceof Error ? err : new Error('图表渲染失败');
      errorRef.current = chartError;
      setError(chartError);
      if (onError) {
        onError(chartError);
      }
    }

  }, [data, baseOption, containerWidth, theme, onError]);

  useEffect(() => {
    return () => {
      if (chartInstance.current) {
        chartInstance.current.dispose();
        chartInstance.current = null;
      }
    };
  }, []);
  
  // 错误状态显示
  if (error) {
    return (
      <div className={`flex flex-col items-center justify-center p-8 ${className}`}>
        <div className="text-red-500 dark:text-red-400 mb-4">
          <svg className="w-12 h-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </div>
        <p className="text-gray-600 dark:text-textSecondary mb-4">图表加载失败</p>
        <button
          onClick={() => {
            setError(null);
            setContainerWidth(chartRef.current?.clientWidth || 0);
          }}
          className="px-4 py-2 bg-blue-500 dark:bg-blue-600 text-white rounded hover:bg-blue-600 dark:hover:bg-blue-700 transition-colors"
        >
          重试
        </button>
      </div>
    );
  }
  
  return <div ref={chartRef} className={className} />;
};

export default ResponsiveChart;
