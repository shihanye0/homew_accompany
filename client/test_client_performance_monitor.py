"""
客户端性能监控器单元测试
"""

import pytest
import time
import sys
import os

# 添加client/src目录到路径
client_dir = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(client_dir, 'src'))

# 直接导入监控器模块,避免触发其他模块的导入问题
import importlib.util
spec = importlib.util.spec_from_file_location(
    "client_performance_monitor",
    os.path.join(client_dir, "src", "utils", "client_performance_monitor.py")
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
ClientPerformanceMonitor = module.ClientPerformanceMonitor


class TestClientPerformanceMonitor:
    """客户端性能监控器测试"""
    
    def test_initialization(self):
        """测试初始化"""
        monitor = ClientPerformanceMonitor(window_size=50)
        
        assert monitor.window_size == 50
        assert len(monitor.fps_history) == 0
        assert len(monitor.detection_times) == 0
        assert len(monitor.memory_usage) == 0
    
    def test_record_frame(self):
        """测试记录帧"""
        monitor = ClientPerformanceMonitor()
        
        # 记录多帧
        for _ in range(5):
            time.sleep(0.01)  # 模拟帧间隔
            monitor.record_frame()
        
        assert len(monitor.fps_history) > 0
        
        # 验证FPS在合理范围内
        stats = monitor.get_statistics()
        assert stats["fps"]["avg"] > 0
        assert stats["fps"]["avg"] < 200  # 不应该超过200 FPS
    
    def test_record_detection_time(self):
        """测试记录检测时间"""
        monitor = ClientPerformanceMonitor()
        
        # 记录多次检测时间
        test_times = [0.05, 0.08, 0.12, 0.06, 0.09]
        for t in test_times:
            monitor.record_detection_time(t)
        
        assert len(monitor.detection_times) == 5
        
        stats = monitor.get_statistics()
        assert stats["detection_time"]["avg"] == pytest.approx(0.08, rel=0.01)
        assert stats["detection_time"]["min"] == 0.05
        assert stats["detection_time"]["max"] == 0.12
    
    def test_record_memory(self):
        """测试记录内存使用"""
        monitor = ClientPerformanceMonitor()
        
        # 记录多次内存
        for _ in range(3):
            monitor.record_memory()
            time.sleep(0.01)
        
        assert len(monitor.memory_usage) > 0
        
        stats = monitor.get_statistics()
        assert stats["memory_mb"]["current"] > 0
        assert stats["memory_mb"]["avg"] > 0
        assert stats["memory_mb"]["peak"] > 0
    
    def test_get_statistics_empty(self):
        """测试空数据统计"""
        monitor = ClientPerformanceMonitor()
        
        stats = monitor.get_statistics()
        
        assert stats["fps"]["current"] == 0.0
        assert stats["fps"]["avg"] == 0.0
        assert stats["detection_time"]["avg"] == 0.0
        assert stats["memory_mb"]["current"] == 0.0
    
    def test_get_statistics_with_data(self):
        """测试有数据的统计"""
        monitor = ClientPerformanceMonitor()
        
        # 添加测试数据
        for _ in range(10):
            time.sleep(0.01)
            monitor.record_frame()
        
        monitor.record_detection_time(0.05)
        monitor.record_detection_time(0.08)
        monitor.record_memory()
        
        stats = monitor.get_statistics()
        
        # 验证所有统计字段存在
        assert "fps" in stats
        assert "detection_time" in stats
        assert "memory_mb" in stats
        assert "uptime_seconds" in stats
        
        # 验证FPS统计
        assert "current" in stats["fps"]
        assert "avg" in stats["fps"]
        assert "min" in stats["fps"]
        assert "max" in stats["fps"]
        
        # 验证检测时间统计
        assert "avg" in stats["detection_time"]
        assert "min" in stats["detection_time"]
        assert "max" in stats["detection_time"]
        
        # 验证内存统计
        assert "current" in stats["memory_mb"]
        assert "avg" in stats["memory_mb"]
        assert "peak" in stats["memory_mb"]
    
    def test_reset_statistics(self):
        """测试重置统计"""
        monitor = ClientPerformanceMonitor()
        
        # 添加一些数据
        for _ in range(5):
            time.sleep(0.01)
            monitor.record_frame()
        monitor.record_detection_time(0.1)
        monitor.record_memory()
        
        # 验证有数据
        assert len(monitor.fps_history) > 0
        assert len(monitor.detection_times) > 0
        assert len(monitor.memory_usage) > 0
        
        # 重置
        monitor.reset_statistics()
        
        # 验证数据已清空
        assert len(monitor.fps_history) == 0
        assert len(monitor.detection_times) == 0
        assert len(monitor.memory_usage) == 0
    
    def test_window_size_limit(self):
        """测试窗口大小限制"""
        monitor = ClientPerformanceMonitor(window_size=10)
        
        # 添加超过窗口大小的数据
        for _ in range(20):
            time.sleep(0.01)
            monitor.record_frame()
        
        # 验证队列大小不超过窗口大小
        assert len(monitor.fps_history) <= 10
    
    def test_get_cpu_usage(self):
        """测试获取CPU使用率"""
        monitor = ClientPerformanceMonitor()
        
        cpu_usage = monitor.get_cpu_usage()
        
        assert cpu_usage >= 0
        assert cpu_usage <= 100
    
    def test_get_thread_count(self):
        """测试获取线程数"""
        monitor = ClientPerformanceMonitor()
        
        thread_count = monitor.get_thread_count()
        
        assert thread_count > 0
    
    def test_check_performance_health_healthy(self):
        """测试健康状态检查 - 健康"""
        monitor = ClientPerformanceMonitor()
        
        # 添加正常性能数据
        for _ in range(10):
            time.sleep(0.01)
            monitor.record_frame()
        
        monitor.record_detection_time(0.03)  # 30ms
        monitor.record_memory()
        
        health = monitor.check_performance_health()
        
        assert health["healthy"] is True
        assert len(health["issues"]) == 0
        assert health["fps"] > 0
        assert health["detection_time_ms"] > 0
        assert health["memory_mb"] > 0
    
    def test_check_performance_health_low_fps(self):
        """测试健康状态检查 - FPS过低"""
        monitor = ClientPerformanceMonitor()
        
        # 模拟低FPS
        for _ in range(10):
            time.sleep(0.1)  # 100ms间隔 = 10 FPS
            monitor.record_frame()
        
        health = monitor.check_performance_health()
        
        assert health["healthy"] is False
        assert any("FPS过低" in issue for issue in health["issues"])
    
    def test_check_performance_health_slow_detection(self):
        """测试健康状态检查 - 检测耗时过长"""
        monitor = ClientPerformanceMonitor()
        
        # 添加正常FPS
        for _ in range(10):
            time.sleep(0.01)
            monitor.record_frame()
        
        # 添加慢检测时间
        monitor.record_detection_time(0.15)  # 150ms
        
        health = monitor.check_performance_health()
        
        assert health["healthy"] is False
        assert any("检测耗时过长" in issue for issue in health["issues"])
    
    def test_thread_safety(self):
        """测试线程安全"""
        import threading
        
        monitor = ClientPerformanceMonitor()
        
        def record_data():
            for _ in range(100):
                monitor.record_frame()
                monitor.record_detection_time(0.05)
                monitor.record_memory()
        
        # 创建多个线程同时记录
        threads = [threading.Thread(target=record_data) for _ in range(5)]
        
        for t in threads:
            t.start()
        
        for t in threads:
            t.join()
        
        # 验证数据完整性
        stats = monitor.get_statistics()
        assert stats["fps"]["avg"] >= 0
        assert stats["detection_time"]["avg"] >= 0
        assert stats["memory_mb"]["avg"] >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
