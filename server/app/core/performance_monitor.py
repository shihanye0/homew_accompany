"""
性能监控器模块

提供API性能监控功能,记录请求响应时间、错误率等指标
"""

import time
import logging
from typing import Dict, List, Optional
from collections import defaultdict
from datetime import datetime, timedelta
from threading import Lock

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """API性能监控器"""
    
    def __init__(self):
        """初始化性能监控器"""
        self.metrics: Dict[str, List[float]] = defaultdict(list)
        self.request_counts: Dict[str, int] = defaultdict(int)
        self.error_counts: Dict[str, int] = defaultdict(int)
        self.lock = Lock()  # 线程安全
        self.start_time = datetime.utcnow()
        
        # 性能阈值配置
        self.slow_request_threshold = 0.2  # 200ms
        self.alert_threshold = 0.5  # 500ms
    
    def record_request(self, endpoint: str, duration: float, status_code: int):
        """
        记录请求
        
        Args:
            endpoint: API端点
            duration: 请求耗时(秒)
            status_code: HTTP状态码
        """
        with self.lock:
            self.metrics[endpoint].append(duration)
            self.request_counts[endpoint] += 1
            
            if status_code >= 400:
                self.error_counts[endpoint] += 1
        
        # 记录慢请求
        if duration > self.slow_request_threshold:
            logger.warning(
                f"慢请求检测",
                extra={
                    "endpoint": endpoint,
                    "duration": f"{duration:.3f}s",
                    "status_code": status_code,
                    "threshold": f"{self.slow_request_threshold}s"
                }
            )
        
        # 记录超慢请求(告警级别)
        if duration > self.alert_threshold:
            logger.error(
                f"超慢请求告警",
                extra={
                    "endpoint": endpoint,
                    "duration": f"{duration:.3f}s",
                    "status_code": status_code,
                    "threshold": f"{self.alert_threshold}s"
                }
            )
    
    def get_statistics(self, endpoint: Optional[str] = None) -> Dict:
        """
        获取统计信息
        
        Args:
            endpoint: 指定端点,None表示所有端点
            
        Returns:
            统计信息字典
        """
        with self.lock:
            if endpoint:
                return self._calculate_endpoint_stats(endpoint)
            
            # 返回所有端点统计
            all_stats = {}
            for ep in self.metrics.keys():
                all_stats[ep] = self._calculate_endpoint_stats(ep)
            
            # 添加全局统计
            all_stats["_global"] = self._calculate_global_stats()
            
            return all_stats
    
    def _calculate_endpoint_stats(self, endpoint: str) -> Dict:
        """
        计算单个端点的统计信息
        
        Args:
            endpoint: API端点
            
        Returns:
            统计信息字典
        """
        durations = self.metrics.get(endpoint, [])
        if not durations:
            return {
                "endpoint": endpoint,
                "count": 0,
                "errors": 0,
                "error_rate": 0.0
            }
        
        sorted_durations = sorted(durations)
        count = len(sorted_durations)
        
        return {
            "endpoint": endpoint,
            "count": self.request_counts[endpoint],
            "errors": self.error_counts[endpoint],
            "error_rate": self.error_counts[endpoint] / self.request_counts[endpoint] if self.request_counts[endpoint] > 0 else 0.0,
            "avg": sum(durations) / count,
            "min": min(durations),
            "max": max(durations),
            "p50": sorted_durations[int(count * 0.5)],
            "p95": sorted_durations[int(count * 0.95)] if count > 20 else sorted_durations[-1],
            "p99": sorted_durations[int(count * 0.99)] if count > 100 else sorted_durations[-1]
        }
    
    def _calculate_global_stats(self) -> Dict:
        """
        计算全局统计信息
        
        Returns:
            全局统计信息字典
        """
        total_requests = sum(self.request_counts.values())
        total_errors = sum(self.error_counts.values())
        
        all_durations = []
        for durations in self.metrics.values():
            all_durations.extend(durations)
        
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        qps = total_requests / uptime if uptime > 0 else 0
        
        return {
            "total_requests": total_requests,
            "total_errors": total_errors,
            "error_rate": total_errors / total_requests if total_requests > 0 else 0.0,
            "uptime_seconds": uptime,
            "qps": qps,
            "endpoints_count": len(self.metrics)
        }
    
    def reset_statistics(self):
        """重置所有统计信息"""
        with self.lock:
            self.metrics.clear()
            self.request_counts.clear()
            self.error_counts.clear()
            self.start_time = datetime.utcnow()
        
        logger.info("性能统计已重置")
    
    def get_slow_requests(self, threshold: Optional[float] = None) -> List[Dict]:
        """
        获取慢请求列表
        
        Args:
            threshold: 慢请求阈值(秒),None使用默认值
            
        Returns:
            慢请求列表
        """
        if threshold is None:
            threshold = self.slow_request_threshold
        
        slow_requests = []
        
        with self.lock:
            for endpoint, durations in self.metrics.items():
                slow_count = sum(1 for d in durations if d > threshold)
                if slow_count > 0:
                    slow_requests.append({
                        "endpoint": endpoint,
                        "slow_count": slow_count,
                        "total_count": len(durations),
                        "slow_rate": slow_count / len(durations),
                        "max_duration": max(durations)
                    })
        
        # 按慢请求数量排序
        slow_requests.sort(key=lambda x: x["slow_count"], reverse=True)
        
        return slow_requests
    
    def check_health(self) -> Dict:
        """
        检查系统健康状态
        
        Returns:
            健康状态字典
        """
        global_stats = self._calculate_global_stats()
        
        # 健康检查规则
        is_healthy = True
        issues = []
        
        # 检查错误率
        if global_stats["error_rate"] > 0.05:  # 5%
            is_healthy = False
            issues.append(f"错误率过高: {global_stats['error_rate']:.2%}")
        
        # 检查慢请求
        slow_requests = self.get_slow_requests()
        if slow_requests:
            total_slow = sum(r["slow_count"] for r in slow_requests)
            if total_slow > global_stats["total_requests"] * 0.1:  # 10%
                is_healthy = False
                issues.append(f"慢请求过多: {total_slow}个")
        
        return {
            "healthy": is_healthy,
            "issues": issues,
            "uptime_seconds": global_stats["uptime_seconds"],
            "total_requests": global_stats["total_requests"],
            "error_rate": global_stats["error_rate"],
            "qps": global_stats["qps"]
        }


# 全局性能监控器实例
performance_monitor = PerformanceMonitor()
