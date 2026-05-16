"""
客户端性能监控器

监控客户端应用的性能指标,包括FPS、检测时间、内存使用等
"""

import time
import psutil
import os
from typing import Dict, Optional
from collections import deque
from threading import Lock


class ClientPerformanceMonitor:
    """客户端性能监控器"""
    
    def __init__(self, window_size: int = 100):
        """
        初始化性能监控器
        
        Args:
            window_size: 滑动窗口大小,用于计算平均值
        """
        self.window_size = window_size
        
        # 性能数据队列
        self.fps_history = deque(maxlen=window_size)
        self.detection_times = deque(maxlen=window_size)
        self.memory_usage = deque(maxlen=window_size)
        
        # 时间戳
        self.last_frame_time = time.time()
        self.start_time = time.time()
        
        # 线程锁
        self.lock = Lock()
        
        # 进程对象
        self.process = psutil.Process(os.getpid())
    
    def record_frame(self):
        """记录一帧,用于计算FPS"""
        with self.lock:
            current_time = time.time()
            
            if self.last_frame_time > 0:
                frame_time = current_time - self.last_frame_time
                if frame_time > 0:
                    fps = 1.0 / frame_time
                    self.fps_history.append(fps)
            
            self.last_frame_time = current_time
    
    def record_detection_time(self, duration: float):
        """
        记录检测耗时
        
        Args:
            duration: 检测耗时(秒)
        """
        with self.lock:
            self.detection_times.append(duration)
    
    def record_memory(self):
        """记录当前内存使用"""
        with self.lock:
            try:
                memory_info = self.process.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                self.memory_usage.append(memory_mb)
            except Exception:
                # 如果获取内存失败,忽略
                pass
    
    def get_statistics(self) -> Dict:
        """
        获取性能统计信息
        
        Returns:
            包含FPS、检测时间、内存使用等统计信息的字典
        """
        with self.lock:
            stats = {
                "fps": self._calculate_fps_stats(),
                "detection_time": self._calculate_detection_stats(),
                "memory_mb": self._calculate_memory_stats(),
                "uptime_seconds": time.time() - self.start_time
            }
            
            return stats
    
    def _calculate_fps_stats(self) -> Dict:
        """计算FPS统计"""
        if not self.fps_history:
            return {
                "current": 0.0,
                "avg": 0.0,
                "min": 0.0,
                "max": 0.0
            }
        
        fps_list = list(self.fps_history)
        
        return {
            "current": fps_list[-1],
            "avg": sum(fps_list) / len(fps_list),
            "min": min(fps_list),
            "max": max(fps_list)
        }
    
    def _calculate_detection_stats(self) -> Dict:
        """计算检测时间统计"""
        if not self.detection_times:
            return {
                "avg": 0.0,
                "min": 0.0,
                "max": 0.0
            }
        
        times_list = list(self.detection_times)
        
        return {
            "avg": sum(times_list) / len(times_list),
            "min": min(times_list),
            "max": max(times_list)
        }
    
    def _calculate_memory_stats(self) -> Dict:
        """计算内存使用统计"""
        if not self.memory_usage:
            return {
                "current": 0.0,
                "avg": 0.0,
                "peak": 0.0
            }
        
        memory_list = list(self.memory_usage)
        
        return {
            "current": memory_list[-1],
            "avg": sum(memory_list) / len(memory_list),
            "peak": max(memory_list)
        }
    
    def reset_statistics(self):
        """重置所有统计数据"""
        with self.lock:
            self.fps_history.clear()
            self.detection_times.clear()
            self.memory_usage.clear()
            self.last_frame_time = time.time()
            self.start_time = time.time()
    
    def get_cpu_usage(self) -> float:
        """
        获取当前进程的CPU使用率
        
        Returns:
            CPU使用率百分比(0-100)
        """
        try:
            return self.process.cpu_percent(interval=0.1)
        except Exception:
            return 0.0
    
    def get_thread_count(self) -> int:
        """
        获取当前进程的线程数
        
        Returns:
            线程数量
        """
        try:
            return self.process.num_threads()
        except Exception:
            return 0
    
    def check_performance_health(self) -> Dict:
        """
        检查性能健康状态
        
        Returns:
            健康状态字典
        """
        stats = self.get_statistics()
        
        is_healthy = True
        issues = []
        
        # 检查FPS
        fps_avg = stats["fps"]["avg"]
        if fps_avg > 0 and fps_avg < 20:
            is_healthy = False
            issues.append(f"FPS过低: {fps_avg:.1f} FPS")
        
        # 检查检测时间
        detection_avg = stats["detection_time"]["avg"]
        if detection_avg > 0.1:  # 100ms
            is_healthy = False
            issues.append(f"检测耗时过长: {detection_avg*1000:.0f}ms")
        
        # 检查内存使用
        memory_current = stats["memory_mb"]["current"]
        if memory_current > 500:  # 500MB
            is_healthy = False
            issues.append(f"内存使用过高: {memory_current:.0f}MB")
        
        return {
            "healthy": is_healthy,
            "issues": issues,
            "fps": fps_avg,
            "detection_time_ms": detection_avg * 1000 if detection_avg > 0 else 0,
            "memory_mb": memory_current
        }


# 全局性能监控器实例
client_performance_monitor = ClientPerformanceMonitor()
