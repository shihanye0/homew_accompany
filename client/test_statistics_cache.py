"""
测试统计计算器的缓存功能
"""

import sys
import os
import time
from datetime import datetime, timedelta

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from analysis.statistics_calculator import StatisticsCalculator


def test_daily_stats_cache():
    """测试每日统计缓存"""
    print("=" * 60)
    print("测试每日统计缓存")
    print("=" * 60)
    
    calculator = StatisticsCalculator()
    user_id = 1
    date = datetime.now().strftime('%Y-%m-%d')
    
    # 第一次调用（无缓存）
    print("\n第一次调用（无缓存）...")
    start_time = time.time()
    stats1 = calculator.calculate_daily_stats(user_id, date)
    time1 = time.time() - start_time
    print(f"耗时: {time1*1000:.2f}ms")
    print(f"结果: {stats1}")
    
    # 第二次调用（有缓存）
    print("\n第二次调用（有缓存）...")
    start_time = time.time()
    stats2 = calculator.calculate_daily_stats(user_id, date)
    time2 = time.time() - start_time
    print(f"耗时: {time2*1000:.2f}ms")
    print(f"结果: {stats2}")
    
    # 验证结果一致
    assert stats1 == stats2, "缓存结果不一致"
    
    # 计算性能提升
    if time1 > 0:
        speedup = time1 / time2 if time2 > 0 else float('inf')
        print(f"\n性能提升: {speedup:.1f}x")
    
    # 查看缓存统计
    cache_stats = calculator.get_cache_statistics()
    print(f"\n缓存统计:")
    print(f"  短期缓存: {cache_stats['short_term']}")
    
    print("\n✓ 每日统计缓存测试通过")


def test_weekly_stats_cache():
    """测试每周统计缓存"""
    print("\n" + "=" * 60)
    print("测试每周统计缓存")
    print("=" * 60)
    
    calculator = StatisticsCalculator()
    user_id = 1
    now = datetime.now()
    year = now.year
    week = now.isocalendar()[1]
    
    # 第一次调用（无缓存）
    print("\n第一次调用（无缓存）...")
    start_time = time.time()
    stats1 = calculator.calculate_weekly_stats(user_id, year, week)
    time1 = time.time() - start_time
    print(f"耗时: {time1*1000:.2f}ms")
    print(f"结果: {stats1}")
    
    # 第二次调用（有缓存）
    print("\n第二次调用（有缓存）...")
    start_time = time.time()
    stats2 = calculator.calculate_weekly_stats(user_id, year, week)
    time2 = time.time() - start_time
    print(f"耗时: {time2*1000:.2f}ms")
    print(f"结果: {stats2}")
    
    # 验证结果一致
    assert stats1 == stats2, "缓存结果不一致"
    
    # 计算性能提升
    if time1 > 0:
        speedup = time1 / time2 if time2 > 0 else float('inf')
        print(f"\n性能提升: {speedup:.1f}x")
    
    print("\n✓ 每周统计缓存测试通过")


def test_monthly_stats_cache():
    """测试每月统计缓存"""
    print("\n" + "=" * 60)
    print("测试每月统计缓存")
    print("=" * 60)
    
    calculator = StatisticsCalculator()
    user_id = 1
    now = datetime.now()
    year = now.year
    month = now.month
    
    # 第一次调用（无缓存）
    print("\n第一次调用（无缓存）...")
    start_time = time.time()
    stats1 = calculator.calculate_monthly_stats(user_id, year, month)
    time1 = time.time() - start_time
    print(f"耗时: {time1*1000:.2f}ms")
    print(f"结果: {stats1}")
    
    # 第二次调用（有缓存）
    print("\n第二次调用（有缓存）...")
    start_time = time.time()
    stats2 = calculator.calculate_monthly_stats(user_id, year, month)
    time2 = time.time() - start_time
    print(f"耗时: {time2*1000:.2f}ms")
    print(f"结果: {stats2}")
    
    # 验证结果一致
    assert stats1 == stats2, "缓存结果不一致"
    
    # 计算性能提升
    if time1 > 0:
        speedup = time1 / time2 if time2 > 0 else float('inf')
        print(f"\n性能提升: {speedup:.1f}x")
    
    print("\n✓ 每月统计缓存测试通过")


def test_focus_trend_cache():
    """测试专注度趋势缓存"""
    print("\n" + "=" * 60)
    print("测试专注度趋势缓存")
    print("=" * 60)
    
    calculator = StatisticsCalculator()
    user_id = 1
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    start_str = start_date.strftime('%Y-%m-%d')
    end_str = end_date.strftime('%Y-%m-%d')
    
    # 第一次调用（无缓存）
    print("\n第一次调用（无缓存）...")
    start_time = time.time()
    trend1 = calculator.get_focus_trend(user_id, start_str, end_str)
    time1 = time.time() - start_time
    print(f"耗时: {time1*1000:.2f}ms")
    print(f"数据点数: {len(trend1)}")
    
    # 第二次调用（有缓存）
    print("\n第二次调用（有缓存）...")
    start_time = time.time()
    trend2 = calculator.get_focus_trend(user_id, start_str, end_str)
    time2 = time.time() - start_time
    print(f"耗时: {time2*1000:.2f}ms")
    print(f"数据点数: {len(trend2)}")
    
    # 验证结果一致
    assert trend1 == trend2, "缓存结果不一致"
    
    # 计算性能提升
    if time1 > 0:
        speedup = time1 / time2 if time2 > 0 else float('inf')
        print(f"\n性能提升: {speedup:.1f}x")
    
    print("\n✓ 专注度趋势缓存测试通过")


def test_cache_expiration():
    """测试缓存过期"""
    print("\n" + "=" * 60)
    print("测试缓存过期")
    print("=" * 60)
    
    calculator = StatisticsCalculator()
    user_id = 1
    date = datetime.now().strftime('%Y-%m-%d')
    
    # 第一次调用
    print("\n第一次调用...")
    stats1 = calculator.calculate_daily_stats(user_id, date)
    print(f"结果: {stats1}")
    
    # 查看缓存统计
    cache_stats = calculator.get_cache_statistics()
    print(f"\n缓存统计（调用后）:")
    print(f"  短期缓存命中率: {cache_stats['short_term']['hit_rate']:.2%}")
    
    # 清空缓存
    print("\n清空缓存...")
    calculator.clear_cache()
    
    # 再次调用（缓存已清空）
    print("\n再次调用（缓存已清空）...")
    stats2 = calculator.calculate_daily_stats(user_id, date)
    print(f"结果: {stats2}")
    
    # 验证结果一致
    assert stats1 == stats2, "清空缓存后结果不一致"
    
    print("\n✓ 缓存过期测试通过")


def test_cache_statistics():
    """测试缓存统计信息"""
    print("\n" + "=" * 60)
    print("测试缓存统计信息")
    print("=" * 60)
    
    calculator = StatisticsCalculator()
    user_id = 1
    date = datetime.now().strftime('%Y-%m-%d')
    
    # 清空缓存
    calculator.clear_cache()
    
    # 多次调用
    print("\n执行多次调用...")
    for i in range(5):
        calculator.calculate_daily_stats(user_id, date)
    
    # 查看缓存统计
    cache_stats = calculator.get_cache_statistics()
    print(f"\n缓存统计:")
    print(f"  实时缓存: {cache_stats['realtime']}")
    print(f"  短期缓存: {cache_stats['short_term']}")
    print(f"  长期缓存: {cache_stats['long_term']}")
    
    # 验证命中率
    short_term = cache_stats['short_term']
    assert short_term['hits'] > 0, "应该有缓存命中"
    assert short_term['hit_rate'] > 0, "命中率应该大于0"
    
    print("\n✓ 缓存统计信息测试通过")


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("统计计算器缓存功能测试")
    print("=" * 60)
    
    try:
        test_daily_stats_cache()
        test_weekly_stats_cache()
        test_monthly_stats_cache()
        test_focus_trend_cache()
        test_cache_expiration()
        test_cache_statistics()
        
        print("\n" + "=" * 60)
        print("✓ 所有测试通过")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
