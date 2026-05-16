/**
 * 图表配置计算器
 * 根据容器尺寸和数据量动态计算响应式图表配置
 */

interface LabelConfig {
  fontSize: number;
  rotate: number;
  interval: number | 'auto';
}

export class ChartConfigCalculator {
  /**
   * 根据容器宽度和数据点数量计算标签配置
   * 
   * @param containerWidth - 容器宽度（像素）
   * @param dataPointCount - 数据点数量
   * @returns 标签配置（字体大小、旋转角度、显示间隔）
   */
  static calculateLabelConfig(
    containerWidth: number,
    dataPointCount: number
  ): LabelConfig {
    let fontSize: number;
    let rotate: number;
    let interval: number | 'auto';
    
    // 根据容器宽度调整字体大小和旋转角度
    if (containerWidth < 600) {
      fontSize = 10;
      rotate = 45;
    } else if (containerWidth < 1200) {
      fontSize = 11;
      rotate = 30;
    } else {
      fontSize = 12;
      rotate = 0;
    }
    
    // 根据数据点数量决定是否跳过标签
    if (dataPointCount > 20) {
      // 显示约10个标签
      interval = Math.floor(dataPointCount / 10);
    } else if (dataPointCount > 10) {
      // 显示约7个标签
      interval = Math.floor(dataPointCount / 7);
    } else {
      // 显示所有标签
      interval = 0;
    }
    
    return { fontSize, rotate, interval };
  }
  
  /**
   * 根据设备类型计算图表高度
   * 
   * @param containerWidth - 容器宽度（像素）
   * @returns 图表高度（像素）
   */
  static calculateChartHeight(containerWidth: number): number {
    if (containerWidth < 768) {
      return 250; // 移动设备
    } else if (containerWidth < 1024) {
      return 300; // 平板设备
    } else {
      return 400; // 桌面设备
    }
  }
  
  /**
   * 生成完整的ECharts配置
   * 
   * @param data - 图表数据数组
   * @param containerWidth - 容器宽度（像素）
   * @param baseOption - 基础ECharts配置
   * @returns 完整的响应式ECharts配置
   */
  static generateChartOption(
    data: any[],
    containerWidth: number,
    baseOption: any
  ): any {
    const labelConfig = this.calculateLabelConfig(
      containerWidth,
      data.length
    );

    // 检测是否为移动设备
    const isMobile = containerWidth < 768;
    
    return {
      ...baseOption,
      grid: {
        ...baseOption.grid,
        // 旋转时需要更多底部空间
        bottom: labelConfig.rotate > 0 ? 80 : 60,
        // 移动设备需要更多左右边距
        left: isMobile ? '5%' : '3%',
        right: isMobile ? '5%' : '4%',
      },
      xAxis: {
        ...baseOption.xAxis,
        axisLabel: {
          ...baseOption.xAxis?.axisLabel,
          fontSize: labelConfig.fontSize,
          rotate: labelConfig.rotate,
          interval: labelConfig.interval,
          formatter: (value: string) => {
            // 限制标签长度，避免过长
            if (typeof value === 'string') {
              return value.length > 10 ? value.substring(0, 10) + '...' : value;
            }
            return value;
          }
        }
      },
      yAxis: {
        ...baseOption.yAxis,
        axisLabel: {
          ...baseOption.yAxis?.axisLabel,
          fontSize: isMobile ? 10 : 12,
        }
      },
      tooltip: {
        ...baseOption.tooltip,
        // 增强tooltip显示完整信息
        formatter: (params: any) => {
          if (Array.isArray(params)) {
            // 多系列情况
            return params.map((item: any) => {
              return `${item.marker} ${item.seriesName}: ${item.value}`;
            }).join('<br/>');
          } else {
            // 单系列情况
            const name = params.name || params.axisValue || '';
            const value = params.value !== undefined ? params.value : '';
            const seriesName = params.seriesName || '';
            
            if (seriesName) {
              return `${name}<br/>${params.marker} ${seriesName}: ${value}`;
            } else {
              return `${name}<br/>${params.marker} ${value}`;
            }
          }
        },
        // 移动设备优化
        confine: isMobile, // 限制在图表区域内
        position: isMobile ? 'top' : undefined,
      },
      legend: {
        ...baseOption.legend,
        // 移动设备使用垂直布局
        orient: isMobile ? 'vertical' : 'horizontal',
        left: isMobile ? 'right' : 'center',
        top: isMobile ? 'middle' : 'top',
        textStyle: {
          fontSize: isMobile ? 10 : 12,
        }
      }
    };
  }
  
  /**
   * 确保首尾标签始终可见的自定义interval函数
   * 
   * @param index - 当前标签索引
   * @param total - 总标签数量
   * @param interval - 计算出的间隔
   * @returns 是否显示该标签
   */
  static shouldShowLabel(index: number, total: number, interval: number): boolean {
    // 首尾标签始终显示
    if (index === 0 || index === total - 1) {
      return true;
    }
    
    // 根据间隔显示
    if (interval === 0) {
      return true;
    }
    
    return index % interval === 0;
  }
}
