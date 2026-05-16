"""
Performance monitoring utilities for desktop client.

This module provides tools for monitoring animation performance, memory usage,
and frame timing to ensure smooth 60fps operation.
"""

import time
import psutil
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from PyQt6.QtCore import QObject, pyqtSignal, QTimer


@dataclass
class FrameMetrics:
    """Metrics for a single frame"""
    timestamp: float
    frame_time: float  # milliseconds
    memory_mb: float
    animation_count: int


@dataclass
class PerformanceStats:
    """Aggregated performance statistics"""
    avg_frame_time: float = 0.0
    max_frame_time: float = 0.0
    min_frame_time: float = float('inf')
    avg_memory_mb: float = 0.0
    max_memory_mb: float = 0.0
    frame_count: int = 0
    dropped_frames: int = 0  # frames > 16.67ms
    
    def update(self, metrics: FrameMetrics):
        """Update statistics with new frame metrics"""
        self.frame_count += 1
        
        # Update frame time stats
        self.avg_frame_time = (
            (self.avg_frame_time * (self.frame_count - 1) + metrics.frame_time) 
            / self.frame_count
        )
        self.max_frame_time = max(self.max_frame_time, metrics.frame_time)
        self.min_frame_time = min(self.min_frame_time, metrics.frame_time)
        
        # Update memory stats
        self.avg_memory_mb = (
            (self.avg_memory_mb * (self.frame_count - 1) + metrics.memory_mb)
            / self.frame_count
        )
        self.max_memory_mb = max(self.max_memory_mb, metrics.memory_mb)
        
        # Count dropped frames (> 16.67ms = below 60fps)
        if metrics.frame_time > 16.67:
            self.dropped_frames += 1


class PerformanceMonitor(QObject):
    """
    Monitors application performance including frame timing and memory usage.
    
    Signals:
        performance_warning: Emitted when performance degrades
        memory_warning: Emitted when memory usage is high
    """
    
    performance_warning = pyqtSignal(str)  # warning message
    memory_warning = pyqtSignal(float)  # memory usage in MB
    
    # Performance thresholds
    TARGET_FRAME_TIME = 16.67  # 60fps
    WARNING_FRAME_TIME = 33.33  # 30fps
    MAX_MEMORY_MB = 200  # Maximum memory usage
    MEMORY_WARNING_THRESHOLD = 150  # Warning threshold
    
    def __init__(self):
        super().__init__()
        
        self.process = psutil.Process()
        self.baseline_memory: Optional[float] = None
        self.last_frame_time: Optional[float] = None
        
        self.frame_history: List[FrameMetrics] = []
        self.max_history_size = 100  # Keep last 100 frames
        
        self.stats = PerformanceStats()
        self.is_monitoring = False
        
        # Timer for periodic checks
        self.check_timer = QTimer()
        self.check_timer.timeout.connect(self._periodic_check)
    
    def start_monitoring(self, interval_ms: int = 1000):
        """
        Start performance monitoring
        
        Args:
            interval_ms: Interval for periodic checks in milliseconds
        """
        if not self.is_monitoring:
            self.is_monitoring = True
            self.baseline_memory = self._get_memory_usage()
            self.check_timer.start(interval_ms)
    
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.is_monitoring = False
        self.check_timer.stop()
    
    def record_frame(self, animation_count: int = 0):
        """
        Record metrics for current frame
        
        Args:
            animation_count: Number of active animations
        """
        current_time = time.time() * 1000  # Convert to milliseconds
        
        # Calculate frame time
        if self.last_frame_time is not None:
            frame_time = current_time - self.last_frame_time
        else:
            frame_time = 0.0
        
        self.last_frame_time = current_time
        
        # Get memory usage
        memory_mb = self._get_memory_usage()
        
        # Create metrics
        metrics = FrameMetrics(
            timestamp=current_time,
            frame_time=frame_time,
            memory_mb=memory_mb,
            animation_count=animation_count
        )
        
        # Update statistics
        if frame_time > 0:  # Skip first frame
            self.stats.update(metrics)
            
            # Add to history
            self.frame_history.append(metrics)
            if len(self.frame_history) > self.max_history_size:
                self.frame_history.pop(0)
            
            # Check for performance issues
            self._check_frame_performance(metrics)
    
    def get_stats(self) -> PerformanceStats:
        """Get current performance statistics"""
        return self.stats
    
    def get_frame_history(self) -> List[FrameMetrics]:
        """Get frame history"""
        return self.frame_history.copy()
    
    def reset_stats(self):
        """Reset performance statistics"""
        self.stats = PerformanceStats()
        self.frame_history.clear()
        self.last_frame_time = None
        self.baseline_memory = self._get_memory_usage()
    
    def check_memory_leak(self) -> bool:
        """
        Check for potential memory leaks
        
        Returns:
            True if memory leak detected (memory > baseline + 5MB)
        """
        if self.baseline_memory is None:
            return False
        
        current_memory = self._get_memory_usage()
        memory_increase = current_memory - self.baseline_memory
        
        return memory_increase > 5.0  # 5MB threshold
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        try:
            memory_info = self.process.memory_info()
            return memory_info.rss / (1024 * 1024)  # Convert to MB
        except Exception:
            return 0.0
    
    def _check_frame_performance(self, metrics: FrameMetrics):
        """Check frame performance and emit warnings if needed"""
        # Check frame time
        if metrics.frame_time > self.WARNING_FRAME_TIME:
            self.performance_warning.emit(
                f"Low FPS detected: {1000/metrics.frame_time:.1f} fps "
                f"(frame time: {metrics.frame_time:.2f}ms)"
            )
        
        # Check memory usage
        if metrics.memory_mb > self.MEMORY_WARNING_THRESHOLD:
            self.memory_warning.emit(metrics.memory_mb)
    
    def _periodic_check(self):
        """Periodic performance check"""
        try:
            # Check for memory leaks
            if self.check_memory_leak():
                current_memory = self._get_memory_usage()
                # Emit memory value only (float), not formatted string
                self.memory_warning.emit(current_memory)
            
            # Check overall performance
            if self.stats.frame_count > 0:
                drop_rate = (self.stats.dropped_frames / self.stats.frame_count) * 100
                if drop_rate > 10:  # More than 10% dropped frames
                    self.performance_warning.emit(
                        f"High frame drop rate: {drop_rate:.1f}% "
                        f"({self.stats.dropped_frames}/{self.stats.frame_count} frames)"
                    )
        except (KeyboardInterrupt, SystemExit):
            # Gracefully handle shutdown
            self.stop_monitoring()
        except Exception as e:
            # Log other exceptions but don't crash
            print(f"[性能监控] 检查失败: {e}")


# Global performance monitor instance
_performance_monitor: Optional[PerformanceMonitor] = None


def get_performance_monitor() -> PerformanceMonitor:
    """Get global performance monitor instance"""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor
