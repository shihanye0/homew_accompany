"""
状态聚合器模块
【性能优化版本】
- 使用有界deque防止内存泄漏
- 使用增量统计替代重复计算
- 添加基于时间的清理
"""

from collections import deque
from typing import Dict, Any, List
from datetime import datetime
import time


class StatusAggregator:
    """状态聚合器类（性能优化版）"""

    def __init__(self, window_size: int = 5, max_buffer_size: int = 100):
        """
        初始化状态聚合器

        Args:
            window_size: 聚合时间窗口（秒）
            max_buffer_size: 缓冲区最大大小（防止内存泄漏）
        """
        self.window_size = window_size
        self.max_buffer_size = max_buffer_size

        # 数据缓冲区（使用有界deque防止内存泄漏）
        self.focus_scores: deque = deque(maxlen=max_buffer_size)
        self.focus_timestamps: deque = deque(maxlen=max_buffer_size)
        self.posture_statuses: deque = deque(maxlen=max_buffer_size)
        self.posture_timestamps: deque = deque(maxlen=max_buffer_size)
        self.alert_events: deque = deque(maxlen=max_buffer_size)

        # 增量统计（避免重复计算）
        self._focus_sum: float = 0.0
        self._focus_count: int = 0
        self._last_cleanup_time: float = time.time()
        self._cleanup_interval: float = 60.0  # 每60秒清理一次

        # 时间戳
        self.last_aggregate_time = datetime.now()

    def add_detection_result(self, result: Dict[str, Any]):
        """
        添加检测结果

        Args:
            result: 检测结果字典
        """
        current_time = time.time()

        # 添加专注度（同时记录时间戳用于清理）
        if 'focus_score' in result:
            focus_score = result['focus_score']
            self.focus_scores.append(focus_score)
            self.focus_timestamps.append(current_time)
            self._focus_sum += focus_score
            self._focus_count += 1

        # 添加姿态状态
        if 'status_text' in result:
            self.posture_statuses.append(result['status_text'])
            self.posture_timestamps.append(current_time)

        # 添加警告事件
        if result.get('is_alert') and result.get('events'):
            for event in result['events']:
                self.alert_events.append({
                    'event_type': event.get('type', 'unknown'),
                    'severity': event.get('severity', 'low'),
                    'duration': event.get('duration', 0),
                    'timestamp': datetime.now().isoformat()
                })

        # 定期清理过期数据
        if current_time - self._last_cleanup_time >= self._cleanup_interval:
            self._cleanup_old_data(current_time)

    def _cleanup_old_data(self, current_time: float):
        """
        清理超出时间窗口的旧数据（性能优化）

        Args:
            current_time: 当前时间戳
        """
        cutoff_time = current_time - self.window_size

        # 清理专注度数据
        while self.focus_timestamps and self.focus_timestamps[0] < cutoff_time:
            removed_score = self.focus_scores.popleft()
            self.focus_timestamps.popleft()
            self._focus_sum -= removed_score
            self._focus_count -= 1

        # 清理姿态数据
        while self.posture_timestamps and self.posture_timestamps[0] < cutoff_time:
            self.posture_statuses.popleft()
            self.posture_timestamps.popleft()

        self._last_cleanup_time = current_time

    def aggregate(self) -> Dict[str, Any]:
        """
        聚合数据（性能优化版：使用增量统计）

        Returns:
            聚合后的数据字典,包含实时和历史数据
        """
        # 计算实时专注度 (最近的值)
        realtime_focus_score = 0.0
        if self.focus_scores:
            realtime_focus_score = self.focus_scores[-1]

        # 【性能优化】使用增量统计而非重复计算平均值
        average_focus_score = 0.0
        if self._focus_count > 0:
            average_focus_score = self._focus_sum / self._focus_count

        # 获取当前姿态状态
        current_posture = "正常"
        if self.posture_statuses:
            current_posture = self.posture_statuses[-1]

        # 获取警告事件
        alert_events = list(self.alert_events)

        # 构建聚合数据
        aggregated_data = {
            # 实时数据
            'realtime': {
                'posture': current_posture,
                'focus_score': round(realtime_focus_score, 2),
                'timestamp': datetime.now().isoformat()
            },
            # 历史数据
            'history': {
                'average_focus': round(average_focus_score, 2),
                'alert_events': alert_events
            },
            # 兼容旧接口
            'focus_score': round(average_focus_score, 2),
            'posture_status': current_posture,
            'camera_status': 'active',
            'timestamp': datetime.now().isoformat()
        }

        # 更新聚合时间
        self.last_aggregate_time = datetime.now()

        return aggregated_data

    def clear_buffer(self):
        """清空缓冲区"""
        self.focus_scores.clear()
        self.focus_timestamps.clear()
        self.posture_statuses.clear()
        self.posture_timestamps.clear()
        self.alert_events.clear()
        self._focus_sum = 0.0
        self._focus_count = 0

    def get_alert_events(self) -> List[Dict[str, Any]]:
        """
        获取警告事件列表

        Returns:
            警告事件列表
        """
        return list(self.alert_events)

    def should_aggregate(self) -> bool:
        """
        判断是否应该聚合

        Returns:
            是否应该聚合
        """
        elapsed = (datetime.now() - self.last_aggregate_time).total_seconds()
        return elapsed >= self.window_size

    def get_buffer_size(self) -> Dict[str, int]:
        """
        获取缓冲区大小

        Returns:
            缓冲区大小字典
        """
        return {
            'focus_scores': len(self.focus_scores),
            'posture_statuses': len(self.posture_statuses),
            'alert_events': len(self.alert_events)
        }

