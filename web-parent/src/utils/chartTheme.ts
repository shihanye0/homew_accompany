/**
 * Chart Theme Configuration
 * 图表主题配置 - 为ECharts提供主题适配
 */

import type { ThemeName } from '../contexts/ThemeContext';

/**
 * 获取图表主题配置
 */
export function getChartTheme(theme: ThemeName) {
  const isDark = theme === 'dark';

  return {
    // 背景色
    backgroundColor: 'transparent',
    
    // 文字颜色
    textStyle: {
      color: isDark ? '#F1F5F9' : '#1E293B',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    },

    // 标题样式
    title: {
      textStyle: {
        color: isDark ? '#F1F5F9' : '#1E293B',
        fontSize: 16,
        fontWeight: 600,
      },
      subtextStyle: {
        color: isDark ? '#94A3B8' : '#64748B',
        fontSize: 12,
      },
    },

    // 图例样式
    legend: {
      textStyle: {
        color: isDark ? '#F1F5F9' : '#1E293B',
      },
      pageTextStyle: {
        color: isDark ? '#F1F5F9' : '#1E293B',
      },
    },

    // 坐标轴样式
    categoryAxis: {
      axisLine: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
      axisTick: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
      axisLabel: {
        color: isDark ? '#94A3B8' : '#64748B',
      },
      splitLine: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
    },

    valueAxis: {
      axisLine: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
      axisTick: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
      axisLabel: {
        color: isDark ? '#94A3B8' : '#64748B',
      },
      splitLine: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
    },

    // 时间轴样式
    timeAxis: {
      axisLine: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
      axisTick: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
      axisLabel: {
        color: isDark ? '#94A3B8' : '#64748B',
      },
      splitLine: {
        lineStyle: {
          color: isDark ? '#334155' : '#E2E8F0',
        },
      },
    },

    // 工具提示样式
    tooltip: {
      backgroundColor: isDark ? '#1E293B' : '#FFFFFF',
      borderColor: isDark ? '#334155' : '#E2E8F0',
      textStyle: {
        color: isDark ? '#F1F5F9' : '#1E293B',
      },
    },

    // 数据区域缩放组件样式
    dataZoom: {
      backgroundColor: isDark ? '#1E293B' : '#F8FAFC',
      dataBackgroundColor: isDark ? '#334155' : '#E2E8F0',
      fillerColor: isDark ? 'rgba(59, 130, 246, 0.2)' : 'rgba(37, 99, 235, 0.2)',
      handleColor: isDark ? '#3B82F6' : '#2563EB',
      handleSize: '100%',
      textStyle: {
        color: isDark ? '#94A3B8' : '#64748B',
      },
    },

    // 时间线组件样式
    timeline: {
      lineStyle: {
        color: isDark ? '#334155' : '#E2E8F0',
      },
      itemStyle: {
        color: isDark ? '#3B82F6' : '#2563EB',
      },
      controlStyle: {
        color: isDark ? '#3B82F6' : '#2563EB',
        borderColor: isDark ? '#3B82F6' : '#2563EB',
      },
      checkpointStyle: {
        color: isDark ? '#3B82F6' : '#2563EB',
        borderColor: isDark ? '#60A5FA' : '#3B82F6',
      },
      label: {
        color: isDark ? '#94A3B8' : '#64748B',
      },
    },

    // 视觉映射组件样式
    visualMap: {
      textStyle: {
        color: isDark ? '#F1F5F9' : '#1E293B',
      },
    },

    // 标记点样式
    markPoint: {
      label: {
        color: isDark ? '#F1F5F9' : '#1E293B',
      },
    },

    // 标记线样式
    markLine: {
      label: {
        color: isDark ? '#F1F5F9' : '#1E293B',
      },
    },

    // 标记区域样式
    markArea: {
      label: {
        color: isDark ? '#F1F5F9' : '#1E293B',
      },
    },

    // 颜色调色板
    color: isDark
      ? [
          '#3B82F6', // 蓝色
          '#10B981', // 绿色
          '#F59E0B', // 橙色
          '#EF4444', // 红色
          '#8B5CF6', // 紫色
          '#EC4899', // 粉色
          '#14B8A6', // 青色
          '#F97316', // 深橙色
        ]
      : [
          '#2563EB', // 蓝色
          '#059669', // 绿色
          '#D97706', // 橙色
          '#DC2626', // 红色
          '#7C3AED', // 紫色
          '#DB2777', // 粉色
          '#0D9488', // 青色
          '#EA580C', // 深橙色
        ],
  };
}

/**
 * 应用主题到图表选项
 */
export function applyChartTheme(options: any, theme: ThemeName) {
  const themeConfig = getChartTheme(theme);
  
  return {
    ...options,
    backgroundColor: themeConfig.backgroundColor,
    textStyle: {
      ...options.textStyle,
      ...themeConfig.textStyle,
    },
    color: themeConfig.color,
    // 合并其他主题配置
    title: options.title ? {
      ...options.title,
      textStyle: {
        ...options.title?.textStyle,
        ...themeConfig.title.textStyle,
      },
    } : undefined,
    legend: options.legend ? {
      ...options.legend,
      textStyle: {
        ...options.legend?.textStyle,
        ...themeConfig.legend.textStyle,
      },
    } : undefined,
    tooltip: options.tooltip ? {
      ...options.tooltip,
      ...themeConfig.tooltip,
    } : themeConfig.tooltip,
  };
}
