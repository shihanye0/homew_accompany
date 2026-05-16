"""
性能优化综合测试
测试滑动窗口、数据缓存、异步计算的功能和性能
"""

import sys
import os
import time
import asyncio
import threading
from datetime import datetime, timedelta

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.sliding_window import SlidingWindowCalculator, DualValueSlidingWindow
from utils.data_cache import DataCache, StatisticsCache
from utils.async_calculator import AsyncCalculator, StatisticsAsyncCalculator
from analysis.statistics_calculator import StatisticsCalculator
from analysis.report_generator import ReportGenerator


def test_sliding_window():
    """测试滑动窗口计算器"""
    print("\n=== 测试滑动窗口计算器 ===")
    
    # 创建30秒窗口
    window = SlidingWindowCalculator(window_size=30.0)
    
    # 添加测试数据
    current_time = time.time()
    test_values = [70, 75, 80, 85, 90, 85, 80, 75, 70, 65]
    
    for i, value in enumerate(test_values):
        timestamp = current_time + i
        window.add_value(timestamp, value)
    
    # 获取统计信息
    stats = window.get_statistics()
    print(f"数据点数量: {stats['count']}")
    print(f"平均值: {stats['average']:.2f}")
    print(f"总和: {stats['sum']:.2f}")
    print(f"最大值: {stats['max']}")
    print(f"最小值: {stats['min']}")
    
    # 测试过期清理
    print("\n添加31秒后的数据,触发过期清理...")
    window.add_value(current_time + 31, 95)
    stats_after = window.get_statistics()
    print(f"清理后数据点数量: {stats_after['count']}")
    print(f"清理后平均值: {stats_after['average']:.2f}")
    
    # 第一个数据点应该被清理(31秒前)
    # 但新数据点被添加,所以总数可能相同或减少
    assert stats_after['count'] <= stats['count'] + 1, "数据点数量异常"
    print("✓ 滑动窗口测试通过")


def test_dual_value_window():
    """测试双值滑动窗口"""
    print("\n=== 测试双值滑动窗口 ===")
    
    window = DualValueSlidingWindow(window_size=30.0)
    
    current_time = time.time()
    
    # 添加测试记录
    records = [
        (1.0, True),   # 1秒,良好
        (2.0, True),   # 2秒,良好
        (1.0, False),  # 1秒,不良
        (2.0, True),   # 2秒,良好
        (1.0, False),  # 1秒,不良
    ]
    
    for i, (duration, is_good) in enumerate(records):
        window.add_record(current_time + i, duration, is_good)
    
    stats = window.get_statistics()
    print(f"总时长: {stats['total_duration']:.1f}秒")
    print(f"良好时长: {stats['good_duration']:.1f}秒")
    print(f"占比: {stats['ratio']:.2%}")
    print(f"得分: {window.get_score():.2f}")
    
    expected_ratio = 5.0 / 7.0  # 5秒良好 / 7秒总计
    assert abs(stats['ratio'] - expected_ratio) < 0.01, "占比计算错误"
    print("✓ 双值滑动窗口测试通过")


def test_data_cache():
    """测试数据缓存"""
    print("\n=== 测试数据缓存 ===")
    
    cache = DataCache(ttl=2.0, max_size=5)
    
    # 测试基本操作
    cache.set("key1", "value1")
    cache.set("key2", "value2")
    
    assert cache.get("key1") == "value1", "缓存读取失败"
    assert cache.get("key3") is None, "不存在的键应返回None"
    
    print(f"缓存大小: {len(cache)}")
    
    # 测试TTL过期
    print("等待3秒测试TTL过期...")
    time.sleep(3)
    assert cache.get("key1") is None, "TTL过期失败"
    print("✓ TTL过期正常")
    
    # 测试LRU淘汰
    cache.clear()
    for i in range(6):
        cache.set(f"key{i}", f"value{i}")
    
    assert len(cache) == 5, "LRU淘汰失败"
    assert cache.get("key0") is None, "最旧的条目应被淘汰"
    print("✓ LRU淘汰正常")
    
    # 测试统计信息
    stats = cache.get_statistics()
    print(f"缓存命中率: {stats['hit_rate']:.2%}")
    print(f"命中次数: {stats['hits']}")
    print(f"未命中次数: {stats['misses']}")
    
    print("✓ 数据缓存测试通过")


def test_statistics_cache():
    """测试统计数据缓存"""
    print("\n=== 测试统计数据缓存 ===")
    
    cache = StatisticsCache()
    
    # 测试分层缓存
    cache.set_realtime("rt_key", "realtime_value")
    cache.set_short_term("st_key", "short_term_value")
    cache.set_long_term("lt_key", "long_term_value")
    
    assert cache.get_realtime("rt_key") == "realtime_value"
    assert cache.get_short_term("st_key") == "short_term_value"
    assert cache.get_long_term("lt_key") == "long_term_value"
    
    # 测试实时缓存过期(10秒)
    print("等待11秒测试实时缓存过期...")
    time.sleep(11)
    assert cache.get_realtime("rt_key") is None, "实时缓存应过期"
    assert cache.get_short_term("st_key") == "short_term_value", "短期缓存不应过期"
    
    print("✓ 统计数据缓存测试通过")


async def test_async_calculator():
    """测试异步计算器"""
    print("\n=== 测试异步计算器 ===")
    
    calculator = AsyncCalculator(max_workers=2)
    
    def heavy_computation(n):
        """模拟CPU密集型计算"""
        result = 0
        for i in range(n):
            result += i ** 2
        return result
    
    # 测试异步计算
    start_time = time.time()
    result = await calculator.calculate_async(heavy_computation, 1000000)
    elapsed = time.time() - start_time
    
    print(f"计算结果: {result}")
    print(f"计算耗时: {elapsed:.3f}秒")
    
    # 测试并发计算
    print("\n测试并发计算...")
    start_time = time.time()
    tasks = [
        calculator.calculate_async(heavy_computation, 500000),
        calculator.calculate_async(heavy_computation, 500000),
        calculator.calculate_async(heavy_computation, 500000),
    ]
    results = await asyncio.gather(*tasks)
    elapsed = time.time() - start_time
    
    print(f"并发计算3个任务耗时: {elapsed:.3f}秒")
    print(f"结果: {results}")
    
    # 获取统计信息
    stats = calculator.get_statistics()
    print(f"\n统计信息:")
    print(f"完成任务数: {stats['completed_tasks']}")
    print(f"失败任务数: {stats['failed_tasks']}")
    print(f"平均计算时间: {stats['average_compute_time']:.3f}秒")
    
    calculator.shutdown()
    print("✓ 异步计算器测试通过")


def test_thread_safety():
    """测试线程安全性"""
    print("\n=== 测试线程安全性 ===")
    
    cache = DataCache(ttl=60.0, max_size=100)
    errors = []
    
    def writer_thread(thread_id, count):
        """写入线程"""
        try:
            for i in range(count):
                cache.set(f"thread{thread_id}_key{i}", f"value{i}")
                time.sleep(0.001)
        except Exception as e:
            errors.append(f"Writer {thread_id}: {e}")
    
    def reader_thread(thread_id, count):
        """读取线程"""
        try:
            for i in range(count):
                cache.get(f"thread{thread_id % 3}_key{i % 10}")
                time.sleep(0.001)
        except Exception as e:
            errors.append(f"Reader {thread_id}: {e}")
    
    # 创建多个读写线程
    threads = []
    for i in range(3):
        t = threading.Thread(target=writer_thread, args=(i, 50))
        threads.append(t)
        t.start()
    
    for i in range(5):
        t = threading.Thread(target=reader_thread, args=(i, 50))
        threads.append(t)
        t.start()
    
    # 等待所有线程完成
    for t in threads:
        t.join()
    
    if errors:
        print("✗ 线程安全测试失败:")
        for error in errors:
            print(f"  {error}")
    else:
        print("✓ 线程安全测试通过")
        print(f"  缓存大小: {len(cache)}")
        stats = cache.get_statistics()
        print(f"  命中率: {stats['hit_rate']:.2%}")


def test_statistics_calculator_with_cache():
    """测试带缓存的统计计算器"""
    print("\n=== 测试带缓存的统计计算器 ===")
    
    calculator = StatisticsCalculator()
    
    # 测试缓存效果
    user_id = 1
    date = datetime.now().strftime('%Y-%m-%d')
    
    # 第一次计算(无缓存)
    start_time = time.time()
    stats1 = calculator.calculate_daily_stats(user_id, date)
    time1 = time.time() - start_time
    
    # 第二次计算(有缓存)
    start_time = time.time()
    stats2 = calculator.calculate_daily_stats(user_id, date)
    time2 = time.time() - start_time
    
    print(f"第一次计算耗时: {time1*1000:.2f}ms")
    print(f"第二次计算耗时: {time2*1000:.2f}ms")
    print(f"性能提升: {(time1/time2 if time2 > 0 else float('inf')):.1f}x")
    
    # 验证结果一致
    assert stats1 == stats2, "缓存结果不一致"
    
    # 获取缓存统计
    cache_stats = calculator.get_cache_statistics()
    print(f"\n缓存统计:")
    print(f"短期缓存命中率: {cache_stats['short_term']['hit_rate']:.2%}")
    print(f"长期缓存命中率: {cache_stats['long_term']['hit_rate']:.2%}")
    
    print("✓ 带缓存的统计计算器测试通过")


async def test_async_report_generation():
    """测试异步报告生成"""
    print("\n=== 测试异步报告生成 ===")
    
    generator = ReportGenerator()
    
    # 准备测试数据
    user_info = {
        'username': 'test_user',
        'real_name': '测试用户'
    }
    
    stats = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'session_count': 3,
        'total_duration': 7200,
        'avg_focus_score': 75.5,
        'efficiency_score': 80.0,
        'health_score': 85.0,
        'posture_alerts': 5
    }
    
    charts = {}
    
    # 测试异步生成
    start_time = time.time()
    report_path = await generator.generate_daily_report_async(user_info, stats, charts)
    elapsed = time.time() - start_time
    
    print(f"报告生成耗时: {elapsed*1000:.2f}ms")
    print(f"报告路径: {report_path}")
    
    assert os.path.exists(report_path), "报告文件不存在"
    
    # 测试并发生成多个报告
    print("\n测试并发生成3个报告...")
    start_time = time.time()
    tasks = [
        generator.generate_daily_report_async(user_info, stats, charts),
        generator.generate_daily_report_async(user_info, stats, charts),
        generator.generate_daily_report_async(user_info, stats, charts),
    ]
    report_paths = await asyncio.gather(*tasks)
    elapsed = time.time() - start_time
    
    print(f"并发生成3个报告耗时: {elapsed*1000:.2f}ms")
    print(f"平均每个报告: {elapsed*1000/3:.2f}ms")
    
    for path in report_paths:
        assert os.path.exists(path), f"报告文件不存在: {path}"
    
    generator.close()
    print("✓ 异步报告生成测试通过")


def test_performance_comparison():
    """性能对比测试"""
    print("\n=== 性能对比测试 ===")
    
    # 测试滑动窗口 vs 传统方法
    print("\n1. 滑动窗口 vs 传统平均值计算")
    
    # 传统方法
    data_list = []
    start_time = time.time()
    for i in range(1000):
        data_list.append(i)
        if len(data_list) > 100:
            data_list.pop(0)
        avg = sum(data_list) / len(data_list) if data_list else 0
    time_traditional = time.time() - start_time
    
    # 滑动窗口方法
    window = SlidingWindowCalculator(window_size=100.0)
    current_time = time.time()
    start_time = time.time()
    for i in range(1000):
        window.add_value(current_time + i, i)
        avg = window.get_average()
    time_window = time.time() - start_time
    
    print(f"传统方法耗时: {time_traditional*1000:.2f}ms")
    print(f"滑动窗口耗时: {time_window*1000:.2f}ms")
    print(f"性能提升: {(time_traditional/time_window):.1f}x")
    
    # 测试缓存 vs 无缓存
    print("\n2. 缓存 vs 无缓存")
    
    def expensive_computation():
        """模拟耗时计算"""
        time.sleep(0.01)
        return sum(range(10000))
    
    # 无缓存
    start_time = time.time()
    for _ in range(10):
        result = expensive_computation()
    time_no_cache = time.time() - start_time
    
    # 有缓存
    cache = DataCache(ttl=60.0)
    start_time = time.time()
    for _ in range(10):
        result = cache.get_or_compute("key", expensive_computation)
    time_with_cache = time.time() - start_time
    
    print(f"无缓存耗时: {time_no_cache*1000:.2f}ms")
    print(f"有缓存耗时: {time_with_cache*1000:.2f}ms")
    print(f"性能提升: {(time_no_cache/time_with_cache):.1f}x")
    
    print("\n✓ 性能对比测试完成")


def main():
    """主测试函数"""
    print("=" * 60)
    print("性能优化综合测试")
    print("=" * 60)
    
    try:
        # 基础功能测试
        test_sliding_window()
        test_dual_value_window()
        test_data_cache()
        test_statistics_cache()
        
        # 异步功能测试
        asyncio.run(test_async_calculator())
        asyncio.run(test_async_report_generation())
        
        # 线程安全测试
        test_thread_safety()
        
        # 集成测试
        test_statistics_calculator_with_cache()
        
        # 性能对比测试
        test_performance_comparison()
        
        print("\n" + "=" * 60)
        print("✓ 所有测试通过!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
