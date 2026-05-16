/**
 * Performance Monitor
 * 性能监控工具
 * 
 * 监控动画性能、内存使用和渲染性能
 */

interface PerformanceMetrics {
  fps: number;
  frameTime: number;
  memoryUsage?: number;
  renderCount: number;
  timestamp: number;
}

interface AnimationMetrics {
  name: string;
  duration: number;
  startTime: number;
  endTime?: number;
  frameCount: number;
  droppedFrames: number;
}

class PerformanceMonitor {
  private metrics: PerformanceMetrics[] = [];
  private animationMetrics: Map<string, AnimationMetrics> = new Map();
  private frameCount = 0;
  private lastFrameTime = performance.now();
  private renderCount = 0;
  private isMonitoring = false;
  private rafId: number | null = null;

  // 性能阈值
  private readonly FPS_TARGET = 60;
  private readonly FRAME_BUDGET_MS = 16.67; // 60fps = 16.67ms per frame
  private readonly MAX_METRICS_HISTORY = 100;

  /**
   * 开始监控性能
   */
  startMonitoring(): void {
    if (this.isMonitoring) return;

    this.isMonitoring = true;
    this.frameCount = 0;
    this.lastFrameTime = performance.now();
    this.monitorFrame();

    console.log('[Performance Monitor] Started monitoring');
  }

  /**
   * 停止监控性能
   */
  stopMonitoring(): void {
    if (!this.isMonitoring) return;

    this.isMonitoring = false;
    if (this.rafId !== null) {
      cancelAnimationFrame(this.rafId);
      this.rafId = null;
    }

    console.log('[Performance Monitor] Stopped monitoring');
    this.logSummary();
  }

  /**
   * 监控每一帧
   */
  private monitorFrame = (): void => {
    if (!this.isMonitoring) return;

    const currentTime = performance.now();
    const frameTime = currentTime - this.lastFrameTime;
    const fps = 1000 / frameTime;

    // 记录性能指标
    const metrics: PerformanceMetrics = {
      fps: Math.round(fps),
      frameTime: Math.round(frameTime * 100) / 100,
      renderCount: this.renderCount,
      timestamp: currentTime,
    };

    // 如果支持 performance.memory，记录内存使用
    if ('memory' in performance) {
      const memory = (performance as any).memory;
      metrics.memoryUsage = Math.round(memory.usedJSHeapSize / 1024 / 1024); // MB
    }

    this.metrics.push(metrics);

    // 限制历史记录数量
    if (this.metrics.length > this.MAX_METRICS_HISTORY) {
      this.metrics.shift();
    }

    // 检测性能问题
    if (frameTime > this.FRAME_BUDGET_MS * 1.5) {
      console.warn(
        `[Performance Monitor] Frame time exceeded budget: ${frameTime.toFixed(2)}ms (target: ${this.FRAME_BUDGET_MS}ms)`
      );
    }

    this.frameCount++;
    this.lastFrameTime = currentTime;
    this.rafId = requestAnimationFrame(this.monitorFrame);
  };

  /**
   * 记录渲染次数
   */
  recordRender(): void {
    this.renderCount++;
  }

  /**
   * 开始监控动画
   */
  startAnimation(name: string, duration: number): void {
    const metrics: AnimationMetrics = {
      name,
      duration,
      startTime: performance.now(),
      frameCount: 0,
      droppedFrames: 0,
    };

    this.animationMetrics.set(name, metrics);
    console.log(`[Performance Monitor] Animation started: ${name} (${duration}ms)`);
  }

  /**
   * 结束监控动画
   */
  endAnimation(name: string): void {
    const metrics = this.animationMetrics.get(name);
    if (!metrics) return;

    metrics.endTime = performance.now();
    const actualDuration = metrics.endTime - metrics.startTime;
    const expectedFrames = Math.ceil(metrics.duration / this.FRAME_BUDGET_MS);
    metrics.droppedFrames = Math.max(0, expectedFrames - metrics.frameCount);

    console.log(
      `[Performance Monitor] Animation ended: ${name}`,
      `\n  Expected duration: ${metrics.duration}ms`,
      `\n  Actual duration: ${actualDuration.toFixed(2)}ms`,
      `\n  Frames: ${metrics.frameCount}`,
      `\n  Dropped frames: ${metrics.droppedFrames}`
    );

    // 检测动画性能问题
    if (Math.abs(actualDuration - metrics.duration) > 50) {
      console.warn(
        `[Performance Monitor] Animation duration mismatch: ${name}`,
        `\n  Expected: ${metrics.duration}ms`,
        `\n  Actual: ${actualDuration.toFixed(2)}ms`
      );
    }

    if (metrics.droppedFrames > expectedFrames * 0.1) {
      console.warn(
        `[Performance Monitor] High dropped frame rate: ${name}`,
        `\n  Dropped: ${metrics.droppedFrames}/${expectedFrames} (${((metrics.droppedFrames / expectedFrames) * 100).toFixed(1)}%)`
      );
    }
  }

  /**
   * 获取当前性能指标
   */
  getCurrentMetrics(): PerformanceMetrics | null {
    return this.metrics[this.metrics.length - 1] || null;
  }

  /**
   * 获取平均性能指标
   */
  getAverageMetrics(): Partial<PerformanceMetrics> | null {
    if (this.metrics.length === 0) return null;

    const sum = this.metrics.reduce(
      (acc, m) => ({
        fps: acc.fps + m.fps,
        frameTime: acc.frameTime + m.frameTime,
        memoryUsage: acc.memoryUsage + (m.memoryUsage || 0),
      }),
      { fps: 0, frameTime: 0, memoryUsage: 0 }
    );

    return {
      fps: Math.round(sum.fps / this.metrics.length),
      frameTime: Math.round((sum.frameTime / this.metrics.length) * 100) / 100,
      memoryUsage: Math.round(sum.memoryUsage / this.metrics.length),
    };
  }

  /**
   * 获取性能统计
   */
  getStats(): {
    current: PerformanceMetrics | null;
    average: Partial<PerformanceMetrics> | null;
    min: Partial<PerformanceMetrics> | null;
    max: Partial<PerformanceMetrics> | null;
    animations: AnimationMetrics[];
  } {
    const current = this.getCurrentMetrics();
    const average = this.getAverageMetrics();

    let min: Partial<PerformanceMetrics> | null = null;
    let max: Partial<PerformanceMetrics> | null = null;

    if (this.metrics.length > 0) {
      min = {
        fps: Math.min(...this.metrics.map(m => m.fps)),
        frameTime: Math.min(...this.metrics.map(m => m.frameTime)),
        memoryUsage: Math.min(...this.metrics.filter(m => m.memoryUsage).map(m => m.memoryUsage!)),
      };

      max = {
        fps: Math.max(...this.metrics.map(m => m.fps)),
        frameTime: Math.max(...this.metrics.map(m => m.frameTime)),
        memoryUsage: Math.max(...this.metrics.filter(m => m.memoryUsage).map(m => m.memoryUsage!)),
      };
    }

    return {
      current,
      average,
      min,
      max,
      animations: Array.from(this.animationMetrics.values()),
    };
  }

  /**
   * 输出性能摘要
   */
  private logSummary(): void {
    const stats = this.getStats();

    console.log('=== Performance Monitor Summary ===');
    console.log('Average Metrics:', stats.average);
    console.log('Min Metrics:', stats.min);
    console.log('Max Metrics:', stats.max);
    console.log('Total Frames:', this.frameCount);
    console.log('Total Renders:', this.renderCount);
    console.log('Animations:', stats.animations.length);
    console.log('===================================');
  }

  /**
   * 清除所有数据
   */
  clear(): void {
    this.metrics = [];
    this.animationMetrics.clear();
    this.frameCount = 0;
    this.renderCount = 0;
  }

  /**
   * 检查是否满足性能目标
   */
  meetsPerformanceTargets(): boolean {
    const average = this.getAverageMetrics();
    if (!average) return true;

    return (
      (average.fps || 0) >= this.FPS_TARGET * 0.9 && // 允许 10% 的偏差
      (average.frameTime || 0) <= this.FRAME_BUDGET_MS * 1.1 // 允许 10% 的偏差
    );
  }
}

// 创建全局单例
export const performanceMonitor = new PerformanceMonitor();

// 开发环境下自动启用监控
if (import.meta.env.DEV) {
  performanceMonitor.startMonitoring();
  
  // 暴露到 window 对象以便调试
  (window as any).__performanceMonitor = performanceMonitor;
  
  console.log('[Performance Monitor] Available in window.__performanceMonitor');
}

export default performanceMonitor;
