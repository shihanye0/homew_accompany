"""
数据采样器

提供数据采样策略，减少存储数据量同时保持数据准确性。
"""

import logging
from typing import List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class DataSampler:
    """数据采样器"""
    
    def __init__(self, sample_rate: int = 10):
        """
        初始化数据采样器
        
        Args:
            sample_rate: 采样率，每N条记录采样1条，默认10
        """
        self.sample_rate = sample_rate
        self.counter = 0
    
    def should_sample(self) -> bool:
        """
        判断是否应该采样当前数据点
        
        Returns:
            bool: True表示应该采样，False表示跳过
        """
        self.counter += 1
        if self.counter >= self.sample_rate:
            self.counter = 0
            return True
        return False
    
    def reset_counter(self):
        """重置计数器"""
        self.counter = 0
    
    def sample_trend_data(
        self,
        data_points: List[Any],
        max_points: int = 100
    ) -> List[Any]:
        """
        采样趋势数据，保持数据分布
        
        Args:
            data_points: 原始数据点列表
            max_points: 最大保留点数，默认100
            
        Returns:
            List[Any]: 采样后的数据点列表
        """
        if not data_points:
            return []
        
        # 如果数据点数量小于等于最大点数，直接返回
        if len(data_points) <= max_points:
            return data_points
        
        # 使用等间隔采样
        step = len(data_points) / max_points
        sampled_indices = [int(i * step) for i in range(max_points)]
        sampled_data = [data_points[i] for i in sampled_indices]
        
        logger.debug(f"采样趋势数据: {len(data_points)} -> {len(sampled_data)} 点")
        return sampled_data
    
    def sample_time_series(
        self,
        data_points: List[tuple],
        interval_seconds: int = 60
    ) -> List[tuple]:
        """
        按时间间隔采样时间序列数据
        
        Args:
            data_points: 时间序列数据 [(timestamp, value), ...]
            interval_seconds: 采样间隔（秒），默认60秒
            
        Returns:
            List[tuple]: 采样后的时间序列数据
        """
        if not data_points:
            return []
        
        if len(data_points) <= 1:
            return data_points
        
        sampled_data = [data_points[0]]  # 保留第一个点
        last_timestamp = data_points[0][0]
        
        for timestamp, value in data_points[1:]:
            # 计算时间差
            if isinstance(timestamp, datetime):
                time_diff = (timestamp - last_timestamp).total_seconds()
            else:
                time_diff = timestamp - last_timestamp
            
            # 如果时间差大于等于采样间隔，保留这个点
            if time_diff >= interval_seconds:
                sampled_data.append((timestamp, value))
                last_timestamp = timestamp
        
        # 确保保留最后一个点
        if sampled_data[-1] != data_points[-1]:
            sampled_data.append(data_points[-1])
        
        logger.debug(
            f"按时间采样: {len(data_points)} -> {len(sampled_data)} 点 "
            f"(间隔{interval_seconds}秒)"
        )
        return sampled_data
    
    def sample_by_importance(
        self,
        data_points: List[tuple],
        max_points: int = 100,
        threshold: Optional[float] = None
    ) -> List[tuple]:
        """
        基于重要性采样数据点
        
        保留重要的数据点（如极值点、变化点），丢弃平稳区域的点
        
        Args:
            data_points: 数据点列表 [(timestamp, value), ...]
            max_points: 最大保留点数
            threshold: 变化阈值，超过此阈值的变化点会被保留
            
        Returns:
            List[tuple]: 采样后的数据点列表
        """
        if not data_points or len(data_points) <= max_points:
            return data_points
        
        # 计算自动阈值（如果未提供）
        if threshold is None:
            values = [v for _, v in data_points]
            value_range = max(values) - min(values)
            threshold = value_range * 0.05  # 5%的变化范围
        
        # 保留重要点
        important_points = [data_points[0]]  # 保留第一个点
        last_value = data_points[0][1]
        
        for i in range(1, len(data_points) - 1):
            timestamp, value = data_points[i]
            
            # 计算变化量
            change = abs(value - last_value)
            
            # 如果变化超过阈值，保留这个点
            if change >= threshold:
                important_points.append((timestamp, value))
                last_value = value
        
        # 保留最后一个点
        important_points.append(data_points[-1])
        
        # 如果重要点仍然太多，使用等间隔采样
        if len(important_points) > max_points:
            important_points = self.sample_trend_data(important_points, max_points)
        
        logger.debug(
            f"基于重要性采样: {len(data_points)} -> {len(important_points)} 点 "
            f"(阈值{threshold:.2f})"
        )
        return important_points
    
    def sample_aggregated(
        self,
        data_points: List[tuple],
        bucket_size: int = 10,
        aggregation: str = 'avg'
    ) -> List[tuple]:
        """
        聚合采样：将数据分桶后聚合
        
        Args:
            data_points: 数据点列表 [(timestamp, value), ...]
            bucket_size: 每个桶的大小
            aggregation: 聚合方式 ('avg', 'max', 'min', 'median')
            
        Returns:
            List[tuple]: 聚合后的数据点列表
        """
        if not data_points or len(data_points) <= bucket_size:
            return data_points
        
        aggregated_data = []
        
        for i in range(0, len(data_points), bucket_size):
            bucket = data_points[i:i + bucket_size]
            
            # 使用桶中第一个点的时间戳
            timestamp = bucket[0][0]
            
            # 提取值
            values = [v for _, v in bucket]
            
            # 根据聚合方式计算值
            if aggregation == 'avg':
                aggregated_value = sum(values) / len(values)
            elif aggregation == 'max':
                aggregated_value = max(values)
            elif aggregation == 'min':
                aggregated_value = min(values)
            elif aggregation == 'median':
                sorted_values = sorted(values)
                mid = len(sorted_values) // 2
                aggregated_value = sorted_values[mid]
            else:
                aggregated_value = sum(values) / len(values)  # 默认平均值
            
            aggregated_data.append((timestamp, aggregated_value))
        
        logger.debug(
            f"聚合采样: {len(data_points)} -> {len(aggregated_data)} 点 "
            f"(桶大小{bucket_size}, 方式{aggregation})"
        )
        return aggregated_data
