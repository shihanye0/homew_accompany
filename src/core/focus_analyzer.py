"""
专注度分析模块
"""

import time
from collections import deque
from typing import Dict

from ..utils.config import Config


class FocusAnalyzer:
    """专注度分析器类"""
    
    def __init__(self, focus_window: int = None):
        """
        初始化专注度分析器
        
        Args:
            focus_window: 专注度计算时间窗口（秒），默认使用配置值
        """
        self.focus_window = focus_window or Config.FOCUS_WINDOW
        self.prev_timestamp = time.time()
        self.focus_history = deque()  # (timestamp, duration, is_good)
        self.focus_total = 0.0
        self.focus_good = 0.0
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
            当前专注度得分（0-100）
        """
        now = time.time()
        dt = now - self.prev_timestamp
        self.prev_timestamp = now
        
        # 判断当前状态是否良好（无异常状态）
        is_good = not bool(statuses)
        
        # 记录专注度
        self._record_focus(now, dt, is_good)
        
        # 更新提醒计数器
        self._update_alert_counters(statuses)
        
        return self.get_focus_score()
    
    def _record_focus(self, timestamp: float, duration: float, is_good: bool):
        """
        记录专注度数据
        
        Args:
            timestamp: 时间戳
            duration: 持续时间（秒）
            is_good: 是否处于良好状态
        """
        duration = max(duration, 0.0)
        self.focus_history.append((timestamp, duration, is_good))
        self.focus_total += duration
        if is_good:
            self.focus_good += duration
        
        # 清理超出时间窗口的历史数据
        cutoff = timestamp - self.focus_window
        while self.focus_history and self.focus_history[0][0] < cutoff:
            _, dur, good = self.focus_history.popleft()
            self.focus_total -= dur
            if good:
                self.focus_good -= dur
        
        # 确保值不为负
        self.focus_total = max(self.focus_total, 0.0)
        self.focus_good = max(self.focus_good, 0.0)
    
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
    
    def get_focus_score(self) -> float:
        """
        获取当前专注度得分
        
        Returns:
            专注度得分（0-100）
        """
        if self.focus_total <= 0:
            return 100.0
        
        score = 100.0 * (self.focus_good / self.focus_total)
        return float(max(0.0, min(100.0, score)))
    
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
        获取统计信息
        
        Returns:
            包含统计信息的字典
        """
        return {
            'focus_score': self.get_focus_score(),
            'focus_level': self.get_focus_level(),
            'focus_total_time': self.focus_total,
            'focus_good_time': self.focus_good,
            'window_size': self.focus_window,
            'alert_counters': dict(self.alert_counters),
        }
    
    def reset(self):
        """重置专注度分析器"""
        self.prev_timestamp = time.time()
        self.focus_history.clear()
        self.focus_total = 0.0
        self.focus_good = 0.0
        self.alert_counters = {
            "趴桌": 0,
            "向左张望": 0,
            "向右张望": 0,
            "离座": 0,
        }

