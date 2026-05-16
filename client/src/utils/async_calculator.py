"""
异步计算模块
提供异步计算能力，避免阻塞主线程
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Any, Optional
import threading
import time


class AsyncCalculator:
    """
    异步计算管理器
    
    使用线程池执行CPU密集型计算任务，避免阻塞主线程。
    适用于复杂的统计计算、报告生成等耗时操作。
    """
    
    def __init__(self, max_workers: int = 4):
        """
        初始化异步计算器
        
        Args:
            max_workers: 最大工作线程数，默认4
        """
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.pending_tasks = {}
        self.lock = threading.Lock()
        
        # 统计信息
        self.completed_tasks = 0
        self.failed_tasks = 0
        self.total_compute_time = 0.0
    
    async def calculate_async(self, func: Callable, *args, **kwargs) -> Any:
        """
        异步执行计算函数
        
        Args:
            func: 要执行的函数
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            计算结果
        """
        loop = asyncio.get_event_loop()
        start_time = time.time()
        
        try:
            result = await loop.run_in_executor(
                self.executor,
                func,
                *args
            )
            
            # 更新统计
            elapsed = time.time() - start_time
            with self.lock:
                self.completed_tasks += 1
                self.total_compute_time += elapsed
            
            return result
            
        except Exception as e:
            with self.lock:
                self.failed_tasks += 1
            raise e
    
    def calculate_sync(self, func: Callable, *args, **kwargs) -> Any:
        """
        同步方式提交异步计算（返回Future对象）
        
        Args:
            func: 要执行的函数
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            Future对象
        """
        start_time = time.time()
        
        def wrapped_func():
            try:
                result = func(*args, **kwargs)
                
                # 更新统计
                elapsed = time.time() - start_time
                with self.lock:
                    self.completed_tasks += 1
                    self.total_compute_time += elapsed
                
                return result
            except Exception as e:
                with self.lock:
                    self.failed_tasks += 1
                raise e
        
        return self.executor.submit(wrapped_func)
    
    def shutdown(self, wait: bool = True):
        """
        关闭线程池
        
        Args:
            wait: 是否等待所有任务完成
        """
        self.executor.shutdown(wait=wait)
    
    def get_statistics(self) -> dict:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        with self.lock:
            avg_time = (self.total_compute_time / self.completed_tasks 
                       if self.completed_tasks > 0 else 0.0)
            
            return {
                'completed_tasks': self.completed_tasks,
                'failed_tasks': self.failed_tasks,
                'total_compute_time': self.total_compute_time,
                'average_compute_time': avg_time
            }


class StatisticsAsyncCalculator:
    """
    统计数据异步计算器
    
    专门用于异步计算统计数据，提供常用的统计计算方法。
    """
    
    def __init__(self, max_workers: int = 2):
        """
        初始化统计异步计算器
        
        Args:
            max_workers: 最大工作线程数
        """
        self.calculator = AsyncCalculator(max_workers=max_workers)
    
    @staticmethod
    def _calculate_statistics(data: list) -> dict:
        """
        计算统计数据（CPU密集型）
        
        Args:
            data: 数据列表
            
        Returns:
            统计结果字典
        """
        if not data:
            return {
                'count': 0,
                'sum': 0.0,
                'average': 0.0,
                'max': None,
                'min': None,
                'median': None
            }
        
        count = len(data)
        total = sum(data)
        average = total / count
        max_val = max(data)
        min_val = min(data)
        
        # 计算中位数
        sorted_data = sorted(data)
        if count % 2 == 0:
            median = (sorted_data[count // 2 - 1] + sorted_data[count // 2]) / 2
        else:
            median = sorted_data[count // 2]
        
        return {
            'count': count,
            'sum': total,
            'average': average,
            'max': max_val,
            'min': min_val,
            'median': median
        }
    
    @staticmethod
    def _calculate_trend(data_points: list, window_size: int = 5) -> list:
        """
        计算趋势数据（移动平均）
        
        Args:
            data_points: 数据点列表
            window_size: 移动窗口大小
            
        Returns:
            趋势数据列表
        """
        if len(data_points) < window_size:
            return data_points
        
        trend = []
        for i in range(len(data_points) - window_size + 1):
            window = data_points[i:i + window_size]
            avg = sum(window) / window_size
            trend.append(avg)
        
        return trend
    
    @staticmethod
    def _calculate_distribution(data: list, bins: int = 10) -> dict:
        """
        计算数据分布
        
        Args:
            data: 数据列表
            bins: 分箱数量
            
        Returns:
            分布字典
        """
        if not data:
            return {}
        
        min_val = min(data)
        max_val = max(data)
        
        if min_val == max_val:
            return {f"{min_val}": len(data)}
        
        bin_width = (max_val - min_val) / bins
        distribution = {}
        
        for value in data:
            bin_index = min(int((value - min_val) / bin_width), bins - 1)
            bin_start = min_val + bin_index * bin_width
            bin_end = bin_start + bin_width
            bin_key = f"{bin_start:.1f}-{bin_end:.1f}"
            
            distribution[bin_key] = distribution.get(bin_key, 0) + 1
        
        return distribution
    
    async def calculate_statistics_async(self, data: list) -> dict:
        """
        异步计算统计数据
        
        Args:
            data: 数据列表
            
        Returns:
            统计结果字典
        """
        return await self.calculator.calculate_async(
            self._calculate_statistics,
            data
        )
    
    async def calculate_trend_async(self, data_points: list, window_size: int = 5) -> list:
        """
        异步计算趋势数据
        
        Args:
            data_points: 数据点列表
            window_size: 移动窗口大小
            
        Returns:
            趋势数据列表
        """
        return await self.calculator.calculate_async(
            self._calculate_trend,
            data_points,
            window_size
        )
    
    async def calculate_distribution_async(self, data: list, bins: int = 10) -> dict:
        """
        异步计算数据分布
        
        Args:
            data: 数据列表
            bins: 分箱数量
            
        Returns:
            分布字典
        """
        return await self.calculator.calculate_async(
            self._calculate_distribution,
            data,
            bins
        )
    
    def calculate_statistics_sync(self, data: list):
        """
        同步方式提交统计计算
        
        Args:
            data: 数据列表
            
        Returns:
            Future对象
        """
        return self.calculator.calculate_sync(
            self._calculate_statistics,
            data
        )
    
    def shutdown(self):
        """关闭计算器"""
        self.calculator.shutdown()
    
    def get_statistics(self) -> dict:
        """获取统计信息"""
        return self.calculator.get_statistics()


class ReportAsyncGenerator:
    """
    报告异步生成器
    
    用于异步生成各类报告，避免阻塞主线程。
    """
    
    def __init__(self, max_workers: int = 2):
        """
        初始化报告生成器
        
        Args:
            max_workers: 最大工作线程数
        """
        self.calculator = AsyncCalculator(max_workers=max_workers)
    
    @staticmethod
    def _generate_daily_report(session_data: dict, statistics: dict) -> dict:
        """
        生成日报告（CPU密集型）
        
        Args:
            session_data: 会话数据
            statistics: 统计数据
            
        Returns:
            报告字典
        """
        # 模拟复杂的报告生成逻辑
        report = {
            'date': time.strftime('%Y-%m-%d'),
            'session_count': len(session_data.get('sessions', [])),
            'total_duration': statistics.get('total_duration', 0),
            'average_focus': statistics.get('average_focus', 0),
            'posture_distribution': statistics.get('posture_distribution', {}),
            'recommendations': []
        }
        
        # 生成建议
        if report['average_focus'] < 60:
            report['recommendations'].append('专注度较低，建议增加休息时间')
        
        return report
    
    async def generate_daily_report_async(self, session_data: dict, statistics: dict) -> dict:
        """
        异步生成日报告
        
        Args:
            session_data: 会话数据
            statistics: 统计数据
            
        Returns:
            报告字典
        """
        return await self.calculator.calculate_async(
            self._generate_daily_report,
            session_data,
            statistics
        )
    
    def shutdown(self):
        """关闭生成器"""
        self.calculator.shutdown()
