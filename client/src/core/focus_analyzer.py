"""
专注度分析模块
优化版本：使用滑动窗口算法提升性能
"""

import time
from collections import deque
from typing import Dict

from utils.config import Config
from utils.sliding_window import DualValueSlidingWindow


class FocusAnalyzer:
    """专注度分析器类（性能优化版）"""
    
    def __init__(self, focus_window: int = None):
        """
        初始化专注度分析器
        
        Args:
            focus_window: 专注度计算时间窗口（秒），默认使用配置值
        """
        # 长时间窗口 (5分钟 - 平均专注度) - 使用优化的滑动窗口
        self.long_window = focus_window or Config.FOCUS_WINDOW
        self.long_focus_window = DualValueSlidingWindow(window_size=self.long_window)
        
        # 短时间窗口 (1分钟 - 实时专注度) - 使用优化的滑动窗口
        self.short_window = 60  # 1分钟
        self.short_focus_window = DualValueSlidingWindow(window_size=self.short_window)
        
        # 姿态统计
        self.posture_history = deque()  # (timestamp, posture, duration)
        self.posture_stats = {}  # {posture: total_duration}
        self.current_posture = "正常"
        self.posture_start_time = time.time()
        
        # 专注度趋势数据点 (用于绘制趋势图)
        self.focus_trend_points = deque(maxlen=20)  # 保留最近20个数据点
        self.last_trend_sample_time = time.time()
        self.trend_sample_interval = 15  # 每15秒采样一次
        
        self.prev_timestamp = time.time()
        self.alert_counters: Dict[str, int] = {
            "趴桌": 0,
            "向左张望": 0,
            "向右张望": 0,
            "离座": 0,
        }
    
    def update(self, statuses: list) -> float:
        """
        更新专注度状态
        
        Args:
            statuses: 当前检测到的状态列表
            
        Returns:
            当前实时专注度得分（0-100）
        """
        now = time.time()
        dt = now - self.prev_timestamp
        self.prev_timestamp = now
        
        # 判断当前状态是否良好（无异常状态）
        is_good = not bool(statuses)
        
        # 记录专注度到两个时间窗口
        self._record_focus(now, dt, is_good)
        
        # 记录姿态变化
        current_status = "正常" if not statuses else ", ".join(statuses)
        self._record_posture(now, current_status)
        
        # 更新提醒计数器
        self._update_alert_counters(statuses)
        
        # 采样专注度趋势数据
        self._sample_focus_trend(now)
        
        return self.get_realtime_focus_score()
    
    def _record_focus(self, timestamp: float, duration: float, is_good: bool):
        """
        记录专注度数据到两个时间窗口（优化版：使用滑动窗口）
        
        Args:
            timestamp: 时间戳
            duration: 持续时间（秒）
            is_good: 是否处于良好状态
        """
        duration = max(duration, 0.0)
        
        # 使用优化的滑动窗口记录数据（O(1)复杂度）
        self.long_focus_window.add_record(timestamp, duration, is_good)
        self.short_focus_window.add_record(timestamp, duration, is_good)
    
    def _update_alert_counters(self, statuses: list):
        """
        更新提醒计数器
        
        Args:
            statuses: 当前检测到的状态列表
        """
        # 将所有状态添加到计数器键中（如果不存在）
        for status in statuses:
            if status not in self.alert_counters:
                self.alert_counters[status] = 0
        
        # 更新计数器
        for key in list(self.alert_counters.keys()):
            if key in statuses:
                self.alert_counters[key] += 1
            else:
                self.alert_counters[key] = max(0, self.alert_counters[key] - 1)
    
    def _record_posture(self, timestamp: float, posture: str):
        """
        记录姿态变化
        
        Args:
            timestamp: 时间戳
            posture: 姿态状态
        """
        # 如果姿态发生变化,记录上一个姿态的持续时间
        if posture != self.current_posture:
            duration = timestamp - self.posture_start_time
            if duration > 0:
                self.posture_history.append((self.posture_start_time, self.current_posture, duration))
                
                # 更新姿态统计
                if self.current_posture not in self.posture_stats:
                    self.posture_stats[self.current_posture] = 0.0
                self.posture_stats[self.current_posture] += duration
            
            # 更新当前姿态
            self.current_posture = posture
            self.posture_start_time = timestamp
        
        # 清理超出时间窗口的姿态历史
        cutoff = timestamp - self.long_window
        while self.posture_history and self.posture_history[0][0] < cutoff:
            _, old_posture, old_duration = self.posture_history.popleft()
            if old_posture in self.posture_stats:
                self.posture_stats[old_posture] -= old_duration
                if self.posture_stats[old_posture] <= 0:
                    del self.posture_stats[old_posture]
    
    def _sample_focus_trend(self, timestamp: float):
        """
        采样专注度趋势数据
        
        Args:
            timestamp: 当前时间戳
        """
        # 每隔一定时间采样一次
        if timestamp - self.last_trend_sample_time >= self.trend_sample_interval:
            score = self.get_average_focus_score()
            self.focus_trend_points.append({
                'timestamp': timestamp,
                'score': score
            })
            self.last_trend_sample_time = timestamp
    
    def get_realtime_focus_score(self) -> float:
        """
        获取实时专注度得分 (1分钟窗口) - 优化版
        
        Returns:
            实时专注度得分（0-100）
        """
        return self.short_focus_window.get_score(scale=100.0)
    
    def get_average_focus_score(self) -> float:
        """
        获取平均专注度得分 (5分钟窗口) - 优化版
        
        Returns:
            平均专注度得分（0-100）
        """
        return self.long_focus_window.get_score(scale=100.0)
    
    def get_posture_statistics(self) -> dict:
        """
        获取姿态统计分布
        
        Returns:
            姿态分布字典 {姿态: 占比}
        """
        # 计算当前姿态的持续时间
        now = time.time()
        current_duration = now - self.posture_start_time
        
        # 临时统计(包含当前姿态)
        temp_stats = dict(self.posture_stats)
        if self.current_posture not in temp_stats:
            temp_stats[self.current_posture] = 0.0
        temp_stats[self.current_posture] += current_duration
        
        # 计算总时间
        total_time = sum(temp_stats.values())
        if total_time <= 0:
            return {"正常": 1.0}
        
        # 计算占比
        distribution = {}
        for posture, duration in temp_stats.items():
            distribution[posture] = duration / total_time
        
        return distribution
    
    def get_focus_trend(self, points: int = 10) -> list:
        """
        获取专注度趋势数据点
        
        Args:
            points: 返回的数据点数量
            
        Returns:
            趋势数据点列表 [{timestamp, score}, ...]
        """
        # 返回最近N个数据点
        trend_list = list(self.focus_trend_points)
        if len(trend_list) > points:
            trend_list = trend_list[-points:]
        return trend_list
    
    def get_focus_score(self) -> float:
        """
        获取当前专注度得分(兼容旧接口,返回平均专注度)
        
        Returns:
            专注度得分（0-100）
        """
        return self.get_average_focus_score()
    
    def get_focus_level(self) -> str:
        """
        获取专注度等级
        
        Returns:
            专注度等级："优秀"、"良好"、"需改进"
        """
        score = self.get_focus_score()
        if score >= Config.FOCUS_EXCELLENT:
            return "优秀"
        elif score >= Config.FOCUS_GOOD:
            return "良好"
        else:
            return "需改进"
    
    def get_strong_alert(self) -> str:
        """
        获取强提醒消息（如果存在持续异常）
        
        Returns:
            提醒消息，如果没有则返回空字符串
        """
        for key, count in self.alert_counters.items():
            if count > Config.ALERT_COUNTER_THRESHOLD:
                return f"持续{key}，请立即调整"
        return ""
    
    def get_statistics(self) -> dict:
        """
        获取统计信息 - 优化版
        
        Returns:
            包含统计信息的字典
        """
        # 从滑动窗口获取统计信息
        long_stats = self.long_focus_window.get_statistics()
        
        return {
            'realtime_focus': self.get_realtime_focus_score(),
            'average_focus': self.get_average_focus_score(),
            'focus_score': self.get_average_focus_score(),  # 兼容旧接口
            'focus_level': self.get_focus_level(),
            'current_posture': self.current_posture,
            'posture_distribution': self.get_posture_statistics(),
            'focus_trend': self.get_focus_trend(),
            'focus_total_time': long_stats['total_duration'],
            'focus_good_time': long_stats['good_duration'],
            'window_size': self.long_window,
            'alert_counters': dict(self.alert_counters),
        }
    
    def reset(self):
        """重置专注度分析器 - 优化版"""
        self.prev_timestamp = time.time()
        
        # 重置滑动窗口（替代手动管理的历史数据）
        self.long_focus_window.clear()
        self.short_focus_window.clear()
        
        # 重置姿态统计
        self.posture_history.clear()
        self.posture_stats.clear()
        self.current_posture = "正常"
        self.posture_start_time = time.time()
        
        # 重置趋势数据
        self.focus_trend_points.clear()
        self.last_trend_sample_time = time.time()
        
        # 重置提醒计数器
        self.alert_counters = {
            "趴桌": 0,
            "向左张望": 0,
            "向右张望": 0,
            "离座": 0,
        }
