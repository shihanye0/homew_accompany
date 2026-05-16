import React, { useState, useEffect, useCallback } from "react";
import { Card, Empty, Skeleton } from "antd";
import * as echarts from "echarts";
import { getClassName, isPhone } from "../../types/detection";
import { getDetectionHistory } from "../../api/detection";

interface ObjectStatsChartProps {
  childId: number;
  date: string;
}

interface ObjectStatItem {
  name: string;
  chineseName: string;
  value: number;
  isAlert: boolean;
}

const ObjectStatsChart: React.FC<ObjectStatsChartProps> = ({ childId, date }) => {
  const [stats, setStats] = useState<ObjectStatItem[]>([]);
  const [loading, setLoading] = useState(false);
  const chartRef = React.useRef<HTMLDivElement>(null);
  const chartInstance = React.useRef<echarts.ECharts | null>(null);

  // Load statistics data
  const loadStats = useCallback(async () => {
    if (!childId) return;
    setLoading(true);
    try {
      const history = await getDetectionHistory(childId, date);
      // Count occurrences of each object
      const counts: Record<string, number> = {};
      history.forEach(item => {
        item.detected_objects.forEach(obj => {
          counts[obj] = (counts[obj] || 0) + 1;
        });
      });
      // Convert to chart data (each detection = 10 seconds of usage)
      const chartData: ObjectStatItem[] = Object.entries(counts).map(([key, count]) => ({
        name: key,
        chineseName: getClassName(key),
        value: count * 10,
        isAlert: isPhone(key),
      })).sort((a, b) => b.value - a.value);
      
      setStats(chartData);
    } catch (error) {
      console.error("[ObjectStatsChart] Load failed:", error);
    } finally {
      setLoading(false);
    }
  }, [childId, date]);

  useEffect(() => {
    loadStats();
  }, [loadStats]);

  // Initialize chart
  useEffect(() => {
    if (!chartRef.current) return;
    chartInstance.current = echarts.init(chartRef.current);
    return () => {
      chartInstance.current?.dispose();
    };
  }, []);

  // Update chart
  useEffect(() => {
    if (!chartInstance.current || stats.length === 0) return;

    const option: echarts.EChartsOption = {
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        formatter: (params: any) => {
          const data = params[0];
          return `${data.name}<br/>使用时长: ${data.value} 秒 (${Math.round(data.value / 60)} 分)`;
        },
      },
      grid: { left: "3%", right: "4%", bottom: "3%", top: "3%", containLabel: true },
      xAxis: {
        type: "value",
        name: "秒",
        axisLabel: { formatter: (value: number) => `${value}s` },
      },
      yAxis: {
        type: "category",
        data: stats.map(s => s.chineseName),
        axisLabel: { fontSize: 12 },
      },
      series: [{
        type: "bar",
        data: stats.map(s => ({
          value: s.value,
          itemStyle: {
            color: s.isAlert ? "#ff4d4f" : "#1890ff",
            borderRadius: s.isAlert ? [0, 4, 4, 0] : [0, 4, 4, 0],
          },
        })),
        barWidth: "60%",
        label: {
          show: true,
          position: "right",
          formatter: (params: any) => `${params.value}s`,
          fontSize: 11,
        },
      }],
      animation: true,
      animationDuration: 600,
      animationEasing: "cubicOut",
    };

    chartInstance.current.setOption(option);
  }, [stats]);

  // Handle resize
  useEffect(() => {
    const handleResize = () => chartInstance.current?.resize();
    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  if (loading) {
    return (
      <Card title="物品使用统计" className="shadow-sm dark:bg-surface dark:border-border">
        <Skeleton active paragraph={{ rows: 6 }} />
      </Card>
    );
  }

  if (stats.length === 0) {
    return (
      <Card title="物品使用统计" className="shadow-sm dark:bg-surface dark:border-border">
        <Empty description="暂无物品使用数据" image={Empty.PRESENTED_IMAGE_SIMPLE} />
      </Card>
    );
  }

  return (
    <Card title="物品使用统计" className="shadow-sm dark:bg-surface dark:border-border">
      <div className="mb-3 flex flex-wrap gap-2">
        <span className="text-sm text-gray-500 dark:text-textSecondary">
          <span className="inline-block w-3 h-3 rounded bg-[#ff4d4f] mr-1"></span>需要关注
        </span>
        <span className="text-sm text-gray-500 dark:text-textSecondary">
          <span className="inline-block w-3 h-3 rounded bg-[#1890ff] mr-1"></span>正常物品
        </span>
        <span className="text-xs text-gray-400 dark:text-textSecondary ml-4">
          统计日期: {date}
        </span>
      </div>
      <div ref={chartRef} style={{ width: "100%", height: 250 }}></div>
    </Card>
  );
};

export default ObjectStatsChart;
