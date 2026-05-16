"""
滑动窗口计算器模块
提供O(1)复杂度的滑动窗口统计计算
"""

from collections import deque
from typing import Optional, Tuple


class SlidingWindowCalculator:
    """
    滑动窗口计算器
    
    使用滑动窗口算法实现O(1)复杂度的统计计算，
    避免每次都遍历整个窗口数据。
    
    特性:
    - O(1) 添加新值
    - O(1) 获取平均值、总和
    - O(1) 获取最大值、最小值（使用单调队列）
    - 自动清理过期数据
    """
    
    def __init__(self, window_size: float):
        """
        初始化滑动窗口计算器
        
        Args:
            window_size: 时间窗口大小（秒）
        """
        self.window_size = window_size
        
        # 数据窗口: (timestamp, value)
        self.data_window = deque()
        
        # 缓存的统计值
        self.cached_sum = 0.0
        self.cached_count = 0
        
        # 单调队列用于维护最大值和最小值
        # 存储索引，保持递减顺序（用于最大值）
        self.max_deque = deque()
        # 存储索引，保持递增顺序（用于最小值）
        self.min_deque = deque()
    
    def add_value(self, timestamp: float, value: float):
        """
        添加新值到窗口，O(1)复杂度
        
        Args:
            timestamp: 时间戳
            value: 数值
        """
        # 清理过期数据
        self._cleanup_expired(timestamp)
        
        # 添加新值
        self.data_window.append((timestamp, value))
        self.cached_sum += value
        self.cached_count += 1
        
        # 更新单调队列
        current_index = len(self.data_window) - 1
        
        # 更新最大值队列（保持递减）
        while self.max_deque and self.data_window[self.max_deque[-1]][1] <= value:
            self.max_deque.pop()
        self.max_deque.append(current_index)
        
        # 更新最小值队列（保持递增）
        while self.min_deque and self.data_window[self.min_deque[-1]][1] >= value:
            self.min_deque.pop()
        self.min_deque.append(current_index)
    
    def _cleanup_expired(self, current_timestamp: float):
        """
        清理过期数据
        
        Args:
            current_timestamp: 当前时间戳
        """
        cutoff_time = current_timestamp - self.window_size
        
        # 清理过期数据
        removed_count = 0
        while self.data_window and self.data_window[0][0] < cutoff_time:
            _, value = self.data_window.popleft()
            self.cached_sum -= value
            self.cached_count -= 1
            removed_count += 1
        
        # 更新单调队列的索引
        if removed_count > 0:
            # 清理最大值队列中的过期索引
            while self.max_deque and self.max_deque[0] < removed_count:
                self.max_deque.popleft()
            # 调整索引
            self.max_deque = deque(idx - removed_count for idx in self.max_deque)
            
            # 清理最小值队列中的过期索引
            while self.min_deque and self.min_deque[0] < removed_count:
                self.min_deque.popleft()
            # 调整索引
            self.min_deque = deque(idx - removed_count for idx in self.min_deque)
        
        # 确保值不为负
        self.cached_sum = max(self.cached_sum, 0.0)
        self.cached_count = max(self.cached_count, 0)
    
    def get_average(self) -> float:
        """
        获取平均值，O(1)复杂度
        
        Returns:
            平均值，如果窗口为空则返回0
        """
        if self.cached_count == 0:
            return 0.0
        return self.cached_sum / self.cached_count
    
    def get_sum(self) -> float:
        """
        获取总和，O(1)复杂度
        
        Returns:
            总和
        """
        return self.cached_sum
    
    def get_count(self) -> int:
        """
        获取数据点数量，O(1)复杂度
        
        Returns:
            数据点数量
        """
        return self.cached_count
    
    def get_max(self) -> Optional[float]:
        """
        获取最大值，O(1)复杂度
        
        Returns:
            最大值，如果窗口为空则返回None
        """
        if not self.max_deque:
            return None
        return self.data_window[self.max_deque[0]][1]
    
    def get_min(self) -> Optional[float]:
        """
        获取最小值，O(1)复杂度
        
        Returns:
            最小值，如果窗口为空则返回None
        """
        if not self.min_deque:
            return None
        return self.data_window[self.min_deque[0]][1]
    
    def get_statistics(self) -> dict:
        """
        获取所有统计信息
        
        Returns:
            统计信息字典
        """
        return {
            'count': self.get_count(),
            'sum': self.get_sum(),
            'average': self.get_average(),
            'max': self.get_max(),
            'min': self.get_min(),
            'window_size': self.window_size
        }
    
    def clear(self):
        """清空窗口数据"""
        self.data_window.clear()
        self.max_deque.clear()
        self.min_deque.clear()
        self.cached_sum = 0.0
        self.cached_count = 0


class DualValueSlidingWindow:
    """
    双值滑动窗口计算器
    
    用于计算两个相关值的比率，例如专注时间/总时间。
    适用于FocusAnalyzer中的专注度计算。
    """
    
    def __init__(self, window_size: float):
        """
        初始化双值滑动窗口
        
        Args:
            window_size: 时间窗口大小（秒）
        """
        self.window_size = window_size
        
        # 数据窗口: (timestamp, duration, is_good)
        self.data_window = deque()
        
        # 缓存的统计值
        self.total_duration = 0.0
        self.good_duration = 0.0
    
    def add_record(self, timestamp: float, duration: float, is_good: bool):
        """
        添加记录到窗口
        
        Args:
            timestamp: 时间戳
            duration: 持续时间
            is_good: 是否为良好状态
        """
        duration = max(duration, 0.0)
        
        # 清理过期数据
        self._cleanup_expired(timestamp)
        
        # 添加新记录
        self.data_window.append((timestamp, duration, is_good))
        self.total_duration += duration
        if is_good:
            self.good_duration += duration
    
    def _cleanup_expired(self, current_timestamp: float):
        """
        清理过期数据
        
        Args:
            current_timestamp: 当前时间戳
        """
        cutoff_time = current_timestamp - self.window_size
        
        while self.data_window and self.data_window[0][0] < cutoff_time:
            _, duration, is_good = self.data_window.popleft()
            self.total_duration -= duration
            if is_good:
                self.good_duration -= duration
        
        # 确保值不为负
        self.total_duration = max(self.total_duration, 0.0)
        self.good_duration = max(self.good_duration, 0.0)
    
    def get_ratio(self) -> float:
        """
        获取良好状态占比
        
        Returns:
            占比（0-1），如果总时间为0则返回1.0
        """
        if self.total_duration <= 0:
            return 1.0
        return self.good_duration / self.total_duration
    
    def get_score(self, scale: float = 100.0) -> float:
        """
        获取得分（占比 * 比例）
        
        Args:
            scale: 比例系数，默认100
            
        Returns:
            得分
        """
        return self.get_ratio() * scale
    
    def get_statistics(self) -> dict:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        return {
            'total_duration': self.total_duration,
            'good_duration': self.good_duration,
            'ratio': self.get_ratio(),
            'count': len(self.data_window),
            'window_size': self.window_size
        }
    
    def clear(self):
        """清空窗口数据"""
        self.data_window.clear()
        self.total_duration = 0.0
        self.good_duration = 0.0
