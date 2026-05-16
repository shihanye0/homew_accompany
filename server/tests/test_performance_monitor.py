"""
性能监控器测试
"""

import pytest
import time
from app.core.performance_monitor import PerformanceMonitor


def test_performance_monitor_initialization():
    """测试性能监控器初始化"""
    monitor = PerformanceMonitor()
    
    assert len(monitor.metrics) == 0
    assert len(monitor.request_counts) == 0
    assert len(monitor.error_counts) == 0
    assert monitor.slow_request_threshold == 0.2
    assert monitor.alert_threshold == 0.5


def test_record_request():
    """测试记录请求"""
    monitor = PerformanceMonitor()
    
    # 记录正常请求
    monitor.record_request("GET /api/v1/users", 0.1, 200)
    
    assert monitor.request_counts["GET /api/v1/users"] == 1
    assert monitor.error_counts["GET /api/v1/users"] == 0
    assert len(monitor.metrics["GET /api/v1/users"]) == 1
    assert monitor.metrics["GET /api/v1/users"][0] == 0.1


def test_record_error_request():
    """测试记录错误请求"""
    monitor = PerformanceMonitor()
    
    # 记录错误请求
    monitor.record_request("GET /api/v1/users", 0.15, 404)
    
    assert monitor.request_counts["GET /api/v1/users"] == 1
    assert monitor.error_counts["GET /api/v1/users"] == 1


def test_get_statistics_single_endpoint():
    """测试获取单个端点统计"""
    monitor = PerformanceMonitor()
    
    # 记录多个请求
    for i in range(10):
        monitor.record_request("GET /api/v1/users", 0.1 + i * 0.01, 200)
    
    stats = monitor.get_statistics("GET /api/v1/users")
    
    assert stats["endpoint"] == "GET /api/v1/users"
    assert stats["count"] == 10
    assert stats["errors"] == 0
    assert stats["error_rate"] == 0.0
    assert stats["min"] == 0.1
    assert stats["max"] == 0.19
    assert 0.1 < stats["avg"] < 0.2


def test_get_statistics_all_endpoints():
    """测试获取所有端点统计"""
    monitor = PerformanceMonitor()
    
    # 记录不同端点的请求
    monitor.record_request("GET /api/v1/users", 0.1, 200)
    monitor.record_request("POST /api/v1/users", 0.2, 201)
    monitor.record_request("GET /api/v1/sessions", 0.15, 200)
    
    stats = monitor.get_statistics()
    
    assert "GET /api/v1/users" in stats
    assert "POST /api/v1/users" in stats
    assert "GET /api/v1/sessions" in stats
    assert "_global" in stats
    
    # 检查全局统计
    global_stats = stats["_global"]
    assert global_stats["total_requests"] == 3
    assert global_stats["total_errors"] == 0
    assert global_stats["endpoints_count"] == 3


def test_get_slow_requests():
    """测试获取慢请求"""
    monitor = PerformanceMonitor()
    
    # 记录快速和慢速请求
    monitor.record_request("GET /api/v1/users", 0.1, 200)
    monitor.record_request("GET /api/v1/users", 0.3, 200)
    monitor.record_request("POST /api/v1/sessions", 0.25, 201)
    monitor.record_request("POST /api/v1/sessions", 0.4, 201)
    
    slow_requests = monitor.get_slow_requests(threshold=0.2)
    
    assert len(slow_requests) == 2
    # 按慢请求数量排序
    assert slow_requests[0]["endpoint"] in ["GET /api/v1/users", "POST /api/v1/sessions"]
    assert slow_requests[0]["slow_count"] >= 1


def test_check_health_healthy():
    """测试健康检查 - 健康状态"""
    monitor = PerformanceMonitor()
    
    # 记录正常请求
    for _ in range(10):
        monitor.record_request("GET /api/v1/users", 0.1, 200)
    
    health = monitor.check_health()
    
    assert health["healthy"] is True
    assert len(health["issues"]) == 0
    assert health["total_requests"] == 10
    assert health["error_rate"] == 0.0


def test_check_health_high_error_rate():
    """测试健康检查 - 高错误率"""
    monitor = PerformanceMonitor()
    
    # 记录大量错误请求
    for _ in range(10):
        monitor.record_request("GET /api/v1/users", 0.1, 500)
    
    health = monitor.check_health()
    
    assert health["healthy"] is False
    assert len(health["issues"]) > 0
    assert "错误率过高" in health["issues"][0]


def test_check_health_many_slow_requests():
    """测试健康检查 - 大量慢请求"""
    monitor = PerformanceMonitor()
    
    # 记录大量慢请求
    for _ in range(10):
        monitor.record_request("GET /api/v1/users", 0.3, 200)
    
    health = monitor.check_health()
    
    assert health["healthy"] is False
    assert len(health["issues"]) > 0
    assert "慢请求过多" in health["issues"][0]


def test_reset_statistics():
    """测试重置统计"""
    monitor = PerformanceMonitor()
    
    # 记录一些请求
    monitor.record_request("GET /api/v1/users", 0.1, 200)
    monitor.record_request("POST /api/v1/users", 0.2, 201)
    
    assert len(monitor.metrics) == 2
    
    # 重置统计
    monitor.reset_statistics()
    
    assert len(monitor.metrics) == 0
    assert len(monitor.request_counts) == 0
    assert len(monitor.error_counts) == 0


def test_percentile_calculation():
    """测试百分位数计算"""
    monitor = PerformanceMonitor()
    
    # 记录100个请求,耗时从0.01到1.00秒
    for i in range(1, 101):
        monitor.record_request("GET /api/v1/users", i * 0.01, 200)
    
    stats = monitor.get_statistics("GET /api/v1/users")
    
    # 验证百分位数
    assert 0.4 < stats["p50"] < 0.6  # P50应该在0.5左右
    assert 0.9 < stats["p95"] < 1.0  # P95应该在0.95左右
    assert 0.97 <= stats["p99"] <= 1.0  # P99应该在0.99左右


def test_thread_safety():
    """测试线程安全"""
    import threading
    
    monitor = PerformanceMonitor()
    
    def record_requests():
        for _ in range(100):
            monitor.record_request("GET /api/v1/users", 0.1, 200)
    
    # 创建多个线程同时记录
    threads = [threading.Thread(target=record_requests) for _ in range(10)]
    
    for thread in threads:
        thread.start()
    
    for thread in threads:
        thread.join()
    
    # 验证总请求数
    assert monitor.request_counts["GET /api/v1/users"] == 1000


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
